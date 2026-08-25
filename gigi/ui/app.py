"""
Project GIGI: Next-Gen Desktop Application Launcher.
Launches the Iron Man JARVIS Holographic HUD in a dedicated high-DPI desktop application window,
with automatic backend server initialization and multi-tier GUI fallbacks.
"""

import sys
import time
import threading
import socket
import webbrowser
import uvicorn

from gigi.config import API_HOST, API_PORT
from gigi.api.server import app

def is_port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    """Checks if GIGI backend server is already running on target port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex((host, port)) == 0

def start_server_background():
    """Runs uvicorn backend in background thread if not already running."""
    if not is_port_in_use(API_PORT, API_HOST):
        print("⚡ Starting GIGI Background Server Daemon...")
        config = uvicorn.Config(app=app, host=API_HOST, port=API_PORT, log_level="warning")
        server = uvicorn.Server(config)
        t = threading.Thread(target=server.run, daemon=True)
        t.start()
        time.sleep(1.2)

def launch_pywebview(url: str) -> bool:
    """Tier 1: Attempts launching with pywebview."""
    try:
        import webview
        window = webview.create_window(
            title="⚡ Project GIGI // JARVIS Neural Interface",
            url=url,
            width=1280,
            height=820,
            resizable=True,
            background_color="#030712"
        )
        webview.start(gui="qt")
        return True
    except Exception as e:
        print(f"[*] Note: pywebview window unavailable ({e}). Trying native PyQt6...")
        return False

def launch_pyqt6_webengine(url: str) -> bool:
    """Tier 2: Attempts launching direct PyQt6 QWebEngineView window."""
    try:
        from PyQt6.QtCore import QUrl
        from PyQt6.QtWidgets import QApplication, QMainWindow
        from PyQt6.QtWebEngineWidgets import QWebEngineView

        qt_app = QApplication(sys.argv)
        qt_app.setApplicationName("Project GIGI // JARVIS")

        window = QMainWindow()
        window.setWindowTitle("⚡ Project GIGI // JARVIS Neural Interface")
        window.resize(1280, 820)

        view = QWebEngineView()
        view.setUrl(QUrl(url))
        window.setCentralWidget(view)
        window.show()

        qt_app.exec()
        return True
    except Exception as e:
        print(f"[*] Note: PyQt6 direct engine unavailable ({e}). Falling back to browser HUD...")
        return False

def main():
    """Master entrypoint: Starts server and launches HUD interface."""
    start_server_background()
    url = f"http://localhost:{API_PORT}/"
    
    print(f"⚡ Launching GIGI // JARVIS Neural OS Interface ({url})...")
    
    # Try Tier 1: pywebview
    if launch_pywebview(url):
        return

    # Try Tier 2: Native PyQt6 WebEngine
    if launch_pyqt6_webengine(url):
        return

    # Tier 3: Seamless Desktop Browser Window
    print(f"🚀 Opening Full-Screen JARVIS HUD in your default browser: {url}")
    webbrowser.open(url)

if __name__ == "__main__":
    main()
