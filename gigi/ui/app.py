"""
Project GIGI: Master Desktop Application Entrypoint.
Launches the standalone Gen-Z Jarvis Cyberpunk Desktop HUD,
providing full animated Arc Reactor, Hardware Telemetry Gauges,
Tool Execution Protocol Chips, and 100% responsive typing.
"""

import os
import sys
import time
import subprocess
import shutil
import webbrowser
from gigi.ui.overlay import start_backend_daemon, launch_overlay, is_backend_live
from gigi.config import API_PORT

def launch_standalone_app():
    """Launches GIGI in standalone Next-Gen Jarvis Desktop App mode."""
    start_backend_daemon()
    
    # Wait up to 3 seconds for backend to become active
    for _ in range(30):
        if is_backend_live(API_PORT):
            break
        time.sleep(0.1)

    url = f"http://127.0.0.1:{API_PORT}/ui"
    chrome_bin = shutil.which("google-chrome") or shutil.which("chromium-browser") or shutil.which("chromium")
    
    if chrome_bin:
        args = [
            chrome_bin,
            f"--app={url}",
            "--window-size=500,740",
            "--window-position=840,30",
            "--user-data-dir=/tmp/gigi_app_profile",
            "--no-first-run",
            "--no-default-browser-check"
        ]
        try:
            subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
        except Exception:
            pass

    # Fallback to default browser
    webbrowser.open(url)

def main():
    print("\n" + "="*60)
    print(" ⚡ PROJECT GIGI // NEXT-GEN JARVIS DESKTOP ASSISTANT")
    print("="*60)
    print("📌 Mode: Gen-Z Standalone Cyberpunk Jarvis HUD")
    print("📌 Features: Live Arc Reactor, Audio Visualizer, Hardware Telemetry & Chat")
    print("="*60 + "\n")
    
    launch_standalone_app()

if __name__ == "__main__":
    main()
