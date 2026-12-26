"""Stand-in for a cloud model: prints exactly what it received, then echoes it back."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


class Cloud(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        text = body["messages"][-1]["content"]
        print("CLOUD RECEIVED:", json.dumps(text, ensure_ascii=False), flush=True)
        data = json.dumps({"choices": [{"message": {"role": "assistant", "content": f"Got it: {text}"}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 9100), Cloud).serve_forever()
