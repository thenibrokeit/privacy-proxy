"""Tiny privacy proxy for OpenAI-style chat APIs. Teaching demo, not a security product.

  UPSTREAM=http://127.0.0.1:9100 python3 shield.py      # listens on 127.0.0.1:9000
"""
import json, os, re, urllib.error, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RULES = [
    ("API_KEY", re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16})\b")),
    ("EMAIL", re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")),
    ("PHONE", re.compile(r"(?<!\w)(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]?\d{3}[ .-]?\d{4}(?!\w)")),
]


def load_names(path="names.txt"):
    """Patterns can't recognise names, so you list the ones you care about."""
    p = Path(__file__).with_name(path)
    names = [n.strip() for n in p.read_text().splitlines() if n.strip()] if p.exists() else []
    names.sort(key=len, reverse=True)
    return [("NAME", re.compile(r"\b(?:" + "|".join(map(re.escape, names)) + r")\b", re.I))] if names else []


class Shield:
    """One per request: remembers which placeholder stands for which value."""

    def __init__(self, rules):
        self.rules, self.to_token, self.to_value = rules, {}, {}

    def hide(self, text):
        for label, pattern in self.rules:
            text = pattern.sub(lambda m: self._token(label, m.group()), text)
        return text

    def _token(self, label, value):
        if value not in self.to_token:
            n = sum(t.startswith(f"[{label}_") for t in self.to_token.values()) + 1
            self.to_token[value] = f"[{label}_{n}]"
            self.to_value[f"[{label}_{n}]"] = value
        return self.to_token[value]

    def restore(self, text):
        return re.sub(r"\[[A-Z_]+_\d+\]", lambda m: self.to_value.get(m.group(), m.group()), text)


def walk(node, fn):
    if isinstance(node, str):
        return fn(node)
    if isinstance(node, list):
        return [walk(x, fn) for x in node]
    if isinstance(node, dict):
        return {k: walk(v, fn) for k, v in node.items()}
    return node


class Proxy(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        except ValueError:
            return self.reply(400, {"error": "body must be JSON"})
        if not isinstance(body, dict) or body.get("stream"):
            return self.reply(400, {"error": "need a JSON object, streaming not supported"})
        shield = Shield(RULES + load_names())
        safe = walk(body, shield.hide)
        req = urllib.request.Request(
            os.environ["UPSTREAM"].rstrip("/") + self.path,
            json.dumps(safe).encode(),
            {"Content-Type": "application/json", "Authorization": self.headers.get("Authorization", "")},
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                answer = json.load(r)
        except (urllib.error.URLError, ValueError, OSError) as e:
            return self.reply(502, {"error": f"upstream failed: {type(e).__name__}"})
        self.reply(200, walk(answer, shield.restore))

    def reply(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass  # never log request details


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 9000), Proxy).serve_forever()
