"""
Project GIGI: Next-Gen Desktop Application Launcher.
Launches the Iron Man JARVIS Holographic HUD in a dedicated high-DPI desktop application window.
"""

import sys
import time
import threading
import socket
import uvicorn
import webview

from gigi.config import API_HOST, API_PORT
from gigi.api.server import app

def is_port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    """Checks if GIGI backend server is already running on target port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex((host, port)) == 0

def start_server():
    """Runs uvicorn backend in background thread if not already running."""
    if not is_port_in_use(API_PORT, API_HOST):
        config = uvicorn.Config(app=app, host=API_HOST, port=API_PORT, log_level="warning")
        server = uvicorn.Server(config)
        t = threading.Thread(target=server.run, daemon=True)
        t.start()
        time.sleep(1.0)

def main():
    """Launches the dedicated desktop window for GIGI JARVIS HUD."""
    start_server()
    url = f"http://localhost:{API_PORT}/"
    
    print(f"⚡ Launching GIGI // JARVIS Neural OS Interface ({url})...")
    
    window = webview.create_window(
        title="⚡ Project GIGI // JARVIS Neural Interface",
        url=url,
        width=1280,
        height=820,
        resizable=True,
        background_color="#030712"
    )
    webview.start()

if __name__ == "__main__":
    main()
