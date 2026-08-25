"""
Project GIGI: Next-Gen Desktop Application Launcher.
Launches the Iron Man JARVIS Holographic HUD as a dedicated desktop application window,
with automatic backend daemon initialization and zero-crash browser app window fallbacks.
"""

import sys
import time
import os
import shutil
import subprocess
import socket
import webbrowser
import threading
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
        print("⚡ [1/2] Initializing GIGI Backend Daemon & SQLite Engine...")
        config = uvicorn.Config(app=app, host=API_HOST, port=API_PORT, log_level="warning")
        server = uvicorn.Server(config)
        t = threading.Thread(target=server.run, daemon=True)
        t.start()
        time.sleep(1.2)
    else:
        print("⚡ [1/2] GIGI Backend Server already active on port 8000.")

def launch_standalone_app_window(url: str) -> bool:
    """
    Attempts launching a standalone, frameless desktop app window
    via Chrome/Chromium/Brave/Edge '--app' mode (zero browser tabs or URL bars).
    """
    browser_candidates = [
        "google-chrome",
        "google-chrome-stable",
        "chromium-browser",
        "chromium",
        "brave-browser",
        "microsoft-edge",
        "vivaldi"
    ]
    
    for b in browser_candidates:
        bin_path = shutil.which(b)
        if bin_path:
            try:
                print(f"⚡ [2/2] Launching dedicated Desktop App Window via {b}...")
                subprocess.Popen(
                    [bin_path, f"--app={url}", "--window-size=1280,820"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    start_new_session=True
                )
                return True
            except Exception:
                continue
    return False

def launch_system_browser(url: str) -> bool:
    """Launches the default system desktop browser (Firefox/Chrome/XDG)."""
    print(f"⚡ [2/2] Opening JARVIS Neural Interface in desktop browser ({url})...")
    
    # Try xdg-open first on Linux
    if shutil.which("xdg-open"):
        try:
            subprocess.Popen(
                ["xdg-open", url],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True
            )
            return True
        except Exception:
            pass

    # Fallback to python standard webbrowser
    return webbrowser.open(url)

def main():
    """Master entrypoint: Boots daemon, opens JARVIS HUD, and maintains session."""
    url = f"http://localhost:{API_PORT}/"
    print("\n========================================================")
    print(" ⚡ PROJECT GIGI // JARVIS NEURAL OS INTERFACE v1.0")
    print("========================================================")
    
    start_server_background()

    # Launch desktop app window
    if not launch_standalone_app_window(url):
        launch_system_browser(url)

    print("\n✅ JARVIS Interface is LIVE!")
    print(f"👉 Web HUD: {url}")
    print(f"👉 Swagger API Docs: {url}docs")
    print("\n[Press CTRL+C in this terminal to stop GIGI]\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n⚡ Shutting down GIGI Systems... Good day, Commander.")
        sys.exit(0)

if __name__ == "__main__":
    main()
