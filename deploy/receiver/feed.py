"""Expose only aircraft JSON to the designated LAN consumer."""
import os
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, HTTPServer

PATH = "/data/aircraft.json"
MINI = os.environ["MINI_IP"]


class Feed(HTTPServer):
    def verify_request(self, request, client_address):
        request.settimeout(5)
        return client_address[0] == MINI


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != PATH:
            return self.send_error(404)
        upstream = HTTPConnection("127.0.0.1", 8080, timeout=3)
        try:
            upstream.request("GET", PATH)
            response = upstream.getresponse()
            if response.status != 200:
                return self.send_error(502)
            body = response.read()
        except (HTTPException, OSError):
            return self.send_error(502)
        finally:
            upstream.close()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_request(self, code="-", size="-"):
        if code != 200:
            super().log_request(code, size)


if __name__ == "__main__":
    Feed(("0.0.0.0", 8081), Handler).serve_forever()
