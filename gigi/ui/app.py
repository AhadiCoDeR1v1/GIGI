"""
Project GIGI: Next-Gen Floating Desktop Overlay Launcher.
Launches the Iron Man JARVIS Neural Interface as a compact, always-on-top floating corner HUD
docked on the bottom-right of your Linux Mint screen.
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
        print("⚡ [1/3] Initializing GIGI Neural Backend & SQLite Persistence...")
        config = uvicorn.Config(app=app, host=API_HOST, port=API_PORT, log_level="warning")
        server = uvicorn.Server(config)
        t = threading.Thread(target=server.run, daemon=True)
        t.start()
        time.sleep(1.2)
    else:
        print("⚡ [1/3] GIGI Backend Daemon active on port 8000.")

def pin_window_always_on_top():
    """Uses wmctrl to lock the GIGI window as Always-On-Top on Linux Mint."""
    if shutil.which("wmctrl"):
        # Retry for 5 seconds until window is found and pinned
        for _ in range(10):
            time.sleep(0.5)
            res = subprocess.run(
                ["wmctrl", "-r", "GIGI", "-b", "add,above"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            if res.returncode == 0:
                print("📌 [3/3] Floating Overlay pinned: ALWAYS-ON-TOP ACTIVE.")
                break

def launch_floating_overlay_window(url: str) -> bool:
    """
    Launches a dedicated compact floating corner overlay (width=390, height=560)
    positioned at the bottom-right corner of the user's Linux Mint desktop.
    """
    browser_candidates = [
        "google-chrome",
        "google-chrome-stable",
        "chromium-browser",
        "chromium",
        "brave-browser",
        "microsoft-edge"
    ]
    
    # Calculate bottom-right positioning for 1366x768 or standard screen
    win_w = 400
    win_h = 570
    pos_x = 940
    pos_y = 140

    for b in browser_candidates:
        bin_path = shutil.which(b)
        if bin_path:
            try:
                print(f"⚡ [2/3] Spawning Floating Neural Overlay via {b} (400x570 at bottom-right)...")
                subprocess.Popen(
                    [
                        bin_path,
                        f"--app={url}",
                        f"--window-size={win_w},{win_h}",
                        f"--window-position={pos_x},{pos_y}",
                        "--no-first-run",
                        "--no-default-browser-check"
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    start_new_session=True
                )
                
                # Start background thread to pin window above others
                threading.Thread(target=pin_window_always_on_top, daemon=True).start()
                return True
            except Exception:
                continue
    return False

def launch_system_browser(url: str) -> bool:
    """Fallback if no Chromium-based standalone app mode is detected."""
    print(f"⚡ [2/3] Opening JARVIS Neural Interface in browser ({url})...")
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
    return webbrowser.open(url)

def main():
    """Master entrypoint: Boots daemon, docks floating corner HUD, and maintains session."""
    url = f"http://localhost:{API_PORT}/"
    print("\n" + "="*60)
    print(" ⚡ PROJECT GIGI // JARVIS NEURAL OS OVERLAY v1.0")
    print("="*60)
    
    start_server_background()

    # Launch compact floating overlay
    if not launch_floating_overlay_window(url):
        launch_system_browser(url)

    print("\n" + "-"*60)
    print("✅ GIGI FLOATING OVERLAY IS LIVE & DOCKED!")
    print(f"👉 Local Endpoint: {url}")
    print(f"👉 OpenAPI REST Docs: {url}docs")
    print("📌 Floating on bottom-right of your screen above all apps.")
    print("   (You can freely open Chrome, VS Code, or Terminals on the rest of your screen)")
    print("[Press CTRL+C in this terminal to stop GIGI]")
    print("-"*60 + "\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n⚡ Shutting down GIGI Overlay... Good day, Commander.")
        sys.exit(0)

if __name__ == "__main__":
    main()
