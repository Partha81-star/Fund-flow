"""Start the app: python -m server [--no-browser]"""
import socket
import sys
import threading
import webbrowser

import uvicorn

from server.api import DIST, analyse, app


def free_port(start=8420, tries=20):
    for port in range(start, start + tries):
        with socket.socket() as probe:
            try:
                probe.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    sys.exit(f"No free port between {start} and {start + tries - 1}.")


if __name__ == "__main__":
    if not DIST.exists():
        sys.exit("Frontend not built. Run: cd frontend && npm install && npm run build")
    analyse("demo", 50_000)  # warm up so the first page is instant
    port = free_port()
    if "--no-browser" not in sys.argv:
        threading.Timer(1.0, webbrowser.open, [f"http://localhost:{port}"]).start()
    print(f"Fund Flow is running at http://localhost:{port}  (Ctrl+C to stop)", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
