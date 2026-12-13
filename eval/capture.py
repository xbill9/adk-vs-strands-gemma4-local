"""Log each request body an agent SDK sends to llama-server, then forward it unchanged.

    python3 eval/capture.py OUT.jsonl [PORT]      (listens on PORT, default 8099; forwards to :8080)
Point GEMMA_API at http://127.0.0.1:PORT/v1 to record what the SDK sends.
"""

import http.server
import json
import sys
import urllib.request

OUT, PORT = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8099


class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        with open(OUT, "a") as f:
            f.write(json.dumps({"path": self.path, "body": json.loads(body)}) + "\n")
        req = urllib.request.Request(
            "http://127.0.0.1:8080" + self.path,
            body,
            {"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req) as r:
            self.send_response(r.status)
            for k, v in r.headers.items():
                if k.lower() not in (
                    "transfer-encoding",
                    "connection",
                    "content-length",
                ):
                    self.send_header(k, v)
            self.send_header("Connection", "close")
            self.end_headers()
            while chunk := r.read(4096):
                self.wfile.write(chunk)
                self.wfile.flush()

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
