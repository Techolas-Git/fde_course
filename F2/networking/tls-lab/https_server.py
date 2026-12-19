"""A tiny HTTPS server on port 8443 using certs/site.crt. Run make_certs.sh first."""
import http.server
import json
import ssl


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"status": "ok", "served_over": "HTTPS"}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain("certs/site.crt", "certs/site.key")
server = http.server.HTTPServer(("127.0.0.1", 8443), Handler)
server.socket = ctx.wrap_socket(server.socket, server_side=True)
print("HTTPS server on https://recipes.example.in:8443 (via --resolve)")
server.serve_forever()
