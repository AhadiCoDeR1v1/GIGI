"""
Project GIGI: Master Desktop Application Entrypoint.
Launches the native frameless, translucent Always-On-Top Linux Mint Desktop Assistant,
or falls back to browser HUD if running without an X11/Wayland display server.
"""

import os
import sys
from gigi.ui.overlay import launch_overlay

def main():
    """Master entrypoint: boots backend daemon and launches native floating assistant."""
    print("\n" + "="*60)
    print(" ⚡ PROJECT GIGI // NATIVE DESKTOP ASSISTANT")
    print("="*60)
    print("📌 Mode: Frameless Translucent Always-On-Top Glass")
    print("📌 Position: Docked at Bottom-Right Corner of Linux Mint")
    print("📌 Features: Draggable Header, Live Telemetry, Guardrails & Chat")
    print("="*60 + "\n")
    
    try:
        launch_overlay()
    except Exception as e:
        print(f"[*] Native display notice: {e}")
        print("[*] Launching Web interface at http://localhost:8000/ ...")
        import webbrowser
        webbrowser.open("http://localhost:8000/")

if __name__ == "__main__":
    main()
