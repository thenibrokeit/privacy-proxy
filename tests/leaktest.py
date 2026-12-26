"""Send made-up secrets through a URL and see which ones the fake cloud still received."""
import json, sys, urllib.request
CASES = [  # (what it is, message, the secret)
 ("email", "Write to maya.torres@example.com today", "maya.torres@example.com"),
 ("phone", "Call 604-555-0142 after 5", "604-555-0142"),
 ("API key", "key is sk-demo1234567890abcdefXYZ", "sk-demo1234567890abcdefXYZ"),
 ("listed name", "Maya Torres signed it", "Maya Torres"),
 ("unlisted name", "Daniel Okafor signed it", "Daniel Okafor"),
 ("first name only", "Maya signed it", "Maya"),
 ("street address", "Ship to 482 Alder Lane, Unit 9", "482 Alder Lane"),
 ("password", "the password is plum-Kettle-93", "plum-Kettle-93"),
 ("spelled-out email", "maya dot torres at example dot com", "maya dot torres at example dot com"),
 ("key split by newline", "sk-demo12345\n67890abcdefXYZ", "67890abcdefXYZ"),
 ("international phone", "Call +44 20 7946 0958", "20 7946 0958"),
 ("identifying context", "our only dentist in Fernie is being sued", "only dentist in Fernie"),
]
url, leaks = sys.argv[1], 0
for kind, msg, secret in CASES:
    body = json.dumps({"model": "demo", "messages": [{"role": "user", "content": msg}]}).encode()
    r = urllib.request.urlopen(urllib.request.Request(url + "/v1/chat/completions", body, {"Content-Type": "application/json"}))
    back = json.load(r)["choices"][0]["message"]["content"]
    sent = [json.loads(l.split(": ", 1)[1]) for l in open(sys.argv[2]) if l.startswith("CLOUD RECEIVED")][-1]
    leaked = secret in sent
    leaks += leaked
    print(f"{'LEAKED' if leaked else 'hidden':7} {kind:22} restored={back == 'Got it: ' + msg}  cloud saw: {sent!r}")
print(f"{leaks} of {len(CASES)} leaked")
sys.exit(1 if leaks else 0)
