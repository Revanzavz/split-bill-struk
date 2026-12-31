import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest


@pytest.fixture
def server_tiruan():
    """Server kecil yang meniru llama-server. Ubah .jawaban dan .kode sesuai kebutuhan tes."""

    class Penangan(BaseHTTPRequestHandler):
        def do_POST(self):
            server = self.server
            server.permintaan.append(
                (self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            )
            isi = json.dumps({"choices": [{"message": {"content": server.jawaban}}]}).encode()
            self.send_response(server.kode)
            self.send_header("Content-Length", str(len(isi)))
            self.end_headers()
            self.wfile.write(isi)

        def log_message(self, *_):
            pass

    server = HTTPServer(("127.0.0.1", 0), Penangan)
    server.jawaban, server.kode, server.permintaan = "{}", 200, []
    server.alamat = f"http://127.0.0.1:{server.server_port}/v1"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()
