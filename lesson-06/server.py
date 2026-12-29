"""A web server with the bad habits of real ones, for lesson 6. It gives out the folder tiles.

python3 server.py

It is too busy for the first request of five tiles, and it never answers the first request for tile 10."""

import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

BUSY = {"02", "05", "08", "11", "14"}
SILENT = {"10"}
asked = set()


class Server(SimpleHTTPRequestHandler):
    def do_GET(self):
        tile = self.path.split("/")[-1].removesuffix(".npy")
        first = tile not in asked
        asked.add(tile)
        if first and tile in BUSY:
            self.send_error(503)
        elif first and tile in SILENT:
            time.sleep(3600)
        else:
            super().do_GET()


server = ThreadingHTTPServer(("localhost", 8123), Server)
server.daemon_threads = True
print("Tiles at http://localhost:8123/tiles/")
server.serve_forever()
