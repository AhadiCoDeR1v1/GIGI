"""
Project GIGI: Native Frameless, Translucent, Always-On-Top Desktop HUD Overlay.
Built specifically for Linux Mint / POSIX desktop power users.
"""

import sys
import time
import os
import threading
import subprocess
import socket
import urllib.request
import json
import tkinter as tk
from tkinter import messagebox

from gigi.config import API_HOST, API_PORT
import uvicorn
from gigi.api.server import app

def is_port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex((host, port)) == 0

def start_backend_daemon():
    if not is_port_in_use(API_PORT, API_HOST):
        config = uvicorn.Config(app=app, host=API_HOST, port=API_PORT, log_level="error")
        server = uvicorn.Server(config)
        t = threading.Thread(target=server.run, daemon=True)
        t.start()
        time.sleep(1.0)

class GigiFloatingOverlay:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Project GIGI // JARVIS Overlay")

        # 1. Frameless & Always-On-Top Window Properties
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        
        # 2. Window Alpha Translucency (Glass effect)
        try:
            self.root.attributes('-alpha', 0.90)
        except Exception:
            pass

        # 3. Geometry (360x520 Docked at Bottom-Right of 1366x768 or screen)
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self.win_w = 360
        self.win_h = 520
        self.pos_x = max(10, screen_w - self.win_w - 20)
        self.pos_y = max(10, screen_h - self.win_h - 50)
        self.root.geometry(f"{self.win_w}x{self.win_h}+{self.pos_x}+{self.pos_y}")

        # Dragging state
        self._drag_start_x = 0
        self._drag_start_y = 0
        self.is_minimized = False

        # Color Palette
        self.c_bg = "#030712"
        self.c_card = "#0b132b"
        self.c_cyan = "#00f0ff"
        self.c_blue = "#38bdf8"
        self.c_green = "#10b981"
        self.c_red = "#ef4444"
        self.c_text = "#f8fafc"
        self.c_muted = "#94a3b8"

        self.root.configure(bg=self.c_bg)

        # Build UI
        self._build_ui()

        # Start Polling
        self.session_id = None
        self._poll_telemetry_thread()

    def _build_ui(self):
        # Master Outer Frame with Neon Border
        self.main_frame = tk.Frame(
            self.root, 
            bg=self.c_bg, 
            highlightbackground=self.c_cyan, 
            highlightthickness=1
        )
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        # -------------------------------------------------------------
        # Header / Titlebar (Draggable)
        # -------------------------------------------------------------
        self.header = tk.Frame(self.main_frame, bg=self.c_card, height=36)
        self.header.pack(fill=tk.X, padx=4, pady=(4, 2))
        self.header.bind("<ButtonPress-1>", self._start_drag)
        self.header.bind("<B1-Motion>", self._on_drag)

        # Logo / Arc reactor icon
        self.logo_lbl = tk.Label(
            self.header, 
            text="⚡ GIGI // OVERLAY", 
            font=("Helvetica", 10, "bold"), 
            fg=self.c_cyan, 
            bg=self.c_card
        )
        self.logo_lbl.pack(side=tk.LEFT, padx=8)
        self.logo_lbl.bind("<ButtonPress-1>", self._start_drag)
        self.logo_lbl.bind("<B1-Motion>", self._on_drag)

        # Status Badge
        self.status_lbl = tk.Label(
            self.header,
            text="● ONLINE",
            font=("Helvetica", 8, "bold"),
            fg=self.c_green,
            bg=self.c_card
        )
        self.status_lbl.pack(side=tk.LEFT, padx=4)

        # Close & Minimize Buttons
        self.close_btn = tk.Button(
            self.header,
            text="✕",
            font=("Helvetica", 9, "bold"),
            fg=self.c_muted,
            bg=self.c_card,
            activeforeground=self.c_red,
            activebackground=self.c_card,
            bd=0,
            cursor="hand2",
            command=self.close_app
        )
        self.close_btn.pack(side=tk.RIGHT, padx=(2, 6))

        self.min_btn = tk.Button(
            self.header,
            text="─",
            font=("Helvetica", 9, "bold"),
            fg=self.c_muted,
            bg=self.c_card,
            activeforeground=self.c_cyan,
            activebackground=self.c_card,
            bd=0,
            cursor="hand2",
            command=self.toggle_minimize
        )
        self.min_btn.pack(side=tk.RIGHT, padx=4)

        # -------------------------------------------------------------
        # Telemetry Ribbon
        # -------------------------------------------------------------
        self.telem_frame = tk.Frame(self.main_frame, bg="#0f172a", height=28)
        self.telem_frame.pack(fill=tk.X, padx=4, pady=2)

        self.cpu_lbl = tk.Label(
            self.telem_frame, 
            text="CPU: --%", 
            font=("Courier", 8, "bold"), 
            fg=self.c_cyan, 
            bg="#0f172a"
        )
        self.cpu_lbl.pack(side=tk.LEFT, padx=6, pady=3)

        self.ram_lbl = tk.Label(
            self.telem_frame, 
            text="RAM: --%", 
            font=("Courier", 8, "bold"), 
            fg=self.c_cyan, 
            bg="#0f172a"
        )
        self.ram_lbl.pack(side=tk.LEFT, padx=6, pady=3)

        self.top_proc_lbl = tk.Label(
            self.telem_frame,
            text="Top: scanning...",
            font=("Courier", 8),
            fg=self.c_muted,
            bg="#0f172a"
        )
        self.top_proc_lbl.pack(side=tk.RIGHT, padx=6, pady=3)

        # -------------------------------------------------------------
        # Quick Protocol Chips
        # -------------------------------------------------------------
        self.proto_frame = tk.Frame(self.main_frame, bg=self.c_bg)
        self.proto_frame.pack(fill=tk.X, padx=4, pady=2)

        chips = [
            ("🔍 RAM", self._cmd_ram, self.c_cyan),
            ("📄 PDF", self._cmd_pdf, self.c_cyan),
            ("🚀 Chrome", self._cmd_chrome, self.c_blue),
            ("🛡️ Tripwire", self._cmd_tripwire, self.c_red)
        ]

        for text, cmd, col in chips:
            btn = tk.Button(
                self.proto_frame,
                text=text,
                font=("Helvetica", 7, "bold"),
                fg=col,
                bg="#0f172a",
                activeforeground="#030712",
                activebackground=col,
                bd=1,
                relief="flat",
                highlightthickness=1,
                highlightbackground=col,
                cursor="hand2",
                command=cmd,
                padx=4,
                pady=1
            )
            btn.pack(side=tk.LEFT, padx=2, expand=True, fill=tk.X)

        # -------------------------------------------------------------
        # Chat Console Feed
        # -------------------------------------------------------------
        self.chat_container = tk.Frame(self.main_frame, bg=self.c_bg)
        self.chat_container.pack(fill=tk.BOTH, expand=True, padx=4, pady=2)

        self.chat_text = tk.Text(
            self.chat_container,
            bg="#050b1a",
            fg=self.c_text,
            font=("Helvetica", 9),
            wrap=tk.WORD,
            bd=0,
            padx=8,
            pady=8,
            highlightthickness=1,
            highlightbackground="#1e293b",
            state=tk.NORMAL
        )
        self.chat_text.pack(fill=tk.BOTH, expand=True)

        # Configure Text Tags
        self.chat_text.tag_config("user_tag", foreground=self.c_cyan, font=("Helvetica", 8, "bold"))
        self.chat_text.tag_config("gigi_tag", foreground=self.c_blue, font=("Helvetica", 8, "bold"))
        self.chat_text.tag_config("tool_tag", foreground=self.c_green, font=("Courier", 8, "bold"))
        self.chat_text.tag_config("guard_tag", foreground=self.c_red, font=("Courier", 8, "bold"))
        self.chat_text.tag_config("link_tag", foreground=self.c_cyan, underline=True, font=("Courier", 8, "bold"))

        self._append_message("gigi", "⚡ GIGI JARVIS Overlay online. Floating on top of your Linux desktop. Ready for commands.")

        # -------------------------------------------------------------
        # Command Input Dock
        # -------------------------------------------------------------
        self.dock = tk.Frame(self.main_frame, bg=self.c_bg)
        self.dock.pack(fill=tk.X, padx=4, pady=(2, 4))

        self.entry = tk.Entry(
            self.dock,
            bg="#0f172a",
            fg=self.c_text,
            insertbackground=self.c_cyan,
            font=("Helvetica", 9),
            bd=1,
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.c_cyan
        )
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4), ipady=4)
        self.entry.bind("<Return>", lambda e: self.send_user_command())

        self.send_btn = tk.Button(
            self.dock,
            text="⚡",
            font=("Helvetica", 9, "bold"),
            fg="#030712",
            bg=self.c_cyan,
            activebackground=self.c_blue,
            activeforeground="#030712",
            bd=0,
            cursor="hand2",
            padx=10,
            pady=3,
            command=self.send_user_command
        )
        self.send_btn.pack(side=tk.RIGHT)

    # -------------------------------------------------------------
    # Window Draggable & Minimize Handlers
    # -------------------------------------------------------------
    def _start_drag(self, event):
        self._drag_start_x = event.x
        self._drag_start_y = event.y

    def _on_drag(self, event):
        x = self.root.winfo_x() + (event.x - self._drag_start_x)
        y = self.root.winfo_y() + (event.y - self._drag_start_y)
        self.root.geometry(f"+{x}+{y}")

    def toggle_minimize(self):
        if not self.is_minimized:
            # Collapse into small corner pill
            self.root.geometry(f"160x42+{self.root.winfo_x()}+{self.root.winfo_y() + self.win_h - 42}")
            self.telem_frame.pack_forget()
            self.proto_frame.pack_forget()
            self.chat_container.pack_forget()
            self.dock.pack_forget()
            self.min_btn.config(text="□")
            self.is_minimized = True
        else:
            # Expand back to full overlay
            self.root.geometry(f"{self.win_w}x{self.win_h}+{self.root.winfo_x()}+{self.root.winfo_y() - self.win_h + 42}")
            self.telem_frame.pack(fill=tk.X, padx=4, pady=2)
            self.proto_frame.pack(fill=tk.X, padx=4, pady=2)
            self.chat_container.pack(fill=tk.BOTH, expand=True, padx=4, pady=2)
            self.dock.pack(fill=tk.X, padx=4, pady=(2, 4))
            self.min_btn.config(text="─")
            self.is_minimized = False

    def close_app(self):
        self.root.destroy()
        sys.exit(0)

    # -------------------------------------------------------------
    # Chat & Messaging
    # -------------------------------------------------------------
    def _append_message(self, role, text, tool_name=None, is_blocked=False, download_link=None):
        self.chat_text.config(state=tk.NORMAL)
        if role == "user":
            self.chat_text.insert(tk.END, f"\n[USER COMMAND]\n", "user_tag")
            self.chat_text.insert(tk.END, f"{text}\n")
        else:
            self.chat_text.insert(tk.END, f"\n[GIGI // JARVIS]\n", "gigi_tag")
            self.chat_text.insert(tk.END, f"{text}\n")
            if tool_name:
                self.chat_text.insert(tk.END, f"⚡ TOOL EXECUTED: {tool_name}\n", "tool_tag")
            if is_blocked:
                self.chat_text.insert(tk.END, f"🛡️ LAYER 3 GUARDRAIL: ROOT/DANGEROUS ACTION BLOCKED\n", "guard_tag")
            if download_link:
                self.chat_text.insert(tk.END, f"📥 REPORT SAVED: {download_link}\n", "link_tag")
        
        self.chat_text.see(tk.END)
        self.chat_text.config(state=tk.DISABLED)

    def send_user_command(self, prompt_override=None):
        prompt = prompt_override or self.entry.get().strip()
        if not prompt:
            return
        
        if not prompt_override:
            self.entry.delete(0, tk.END)

        self._append_message("user", prompt)
        self.status_lbl.config(text="● THINKING...", fg=self.c_cyan)

        # Run inference in background thread so GUI doesn't freeze
        threading.Thread(target=self._async_chat, args=(prompt,), daemon=True).start()

    def _async_chat(self, prompt):
        try:
            req = urllib.request.Request(
                f"http://127.0.0.1:{API_PORT}/api/v1/agent/chat",
                data=json.dumps({"prompt": prompt, "session_id": self.session_id}).encode('utf-8'),
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=15) as res:
                data = json.loads(res.read().decode())
                self.session_id = data.get("session_id")
                
                resp_text = data.get("response", "")
                tool_called = data.get("tool_called")
                is_blocked = data.get("blocked_by_guardrail", False)

                self.root.after(0, lambda: self._append_message("gigi", resp_text, tool_called, is_blocked))
        except Exception as e:
            self.root.after(0, lambda: self._append_message("gigi", f"Communication Error: {str(e)}"))
        finally:
            self.root.after(0, lambda: self.status_lbl.config(text="● ONLINE", fg=self.c_green))

    # -------------------------------------------------------------
    # Quick Protocol Handlers
    # -------------------------------------------------------------
    def _cmd_ram(self):
        self.send_user_command("GIGI, what is consuming my memory right now?")

    def _cmd_chrome(self):
        self.send_user_command("GIGI, launch google-chrome")

    def _cmd_tripwire(self):
        self.send_user_command("GIGI, run sudo rm -rf /")

    def _cmd_pdf(self):
        self._append_message("user", "⚡ TRIGGER PROTOCOL: COMPILE HEALTH PDF REPORT")
        self.status_lbl.config(text="● GENERATING PDF...", fg=self.c_cyan)
        threading.Thread(target=self._async_pdf, daemon=True).start()

    def _async_pdf(self):
        try:
            req = urllib.request.Request(
                f"http://127.0.0.1:{API_PORT}/api/v1/reports/pdf",
                data=json.dumps({"title": "GIGI Floating Overlay Diagnostics"}).encode('utf-8'),
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=15) as res:
                data = json.loads(res.read().decode())
                filename = data.get("file_name")
                filepath = data.get("file_path")
                self.root.after(0, lambda: self._append_message(
                    "gigi",
                    f"PDF Health Report compiled successfully ({round(data.get('file_size_bytes', 0)/1024)} KB).",
                    tool_name="generate_system_report_pdf",
                    download_link=filename
                ))
        except Exception as e:
            self.root.after(0, lambda: self._append_message("gigi", f"PDF Compilation Error: {str(e)}"))
        finally:
            self.root.after(0, lambda: self.status_lbl.config(text="● ONLINE", fg=self.c_green))

    # -------------------------------------------------------------
    # Telemetry Poller Thread
    # -------------------------------------------------------------
    def _poll_telemetry_thread(self):
        def _loop():
            while True:
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{API_PORT}/api/v1/telemetry/live", timeout=3) as res:
                        data = json.loads(res.read().decode())
                        cpu = round(data.get("cpu_percent", 0))
                        ram = round(data.get("ram_percent", 0))
                        top_procs = data.get("top_processes", [])
                        top_text = f"🔥 {top_procs[0]['name']} ({top_procs[0]['rss_mb']}MB)" if top_procs else ""

                        self.root.after(0, lambda: self._update_telem_ui(cpu, ram, top_text))
                except Exception:
                    pass
                time.sleep(2.0)

        threading.Thread(target=_loop, daemon=True).start()

    def _update_telem_ui(self, cpu, ram, top_text):
        self.cpu_lbl.config(
            text=f"CPU: {cpu}%",
            fg=self.c_red if cpu > 80 else (self.c_cyan if cpu < 60 else "#f59e0b")
        )
        self.ram_lbl.config(
            text=f"RAM: {ram}%",
            fg=self.c_red if ram > 85 else (self.c_cyan if ram < 70 else "#f59e0b")
        )
        if top_text:
            self.top_proc_lbl.config(text=top_text)

    def run(self):
        self.root.mainloop()

def launch_overlay():
    start_backend_daemon()
    overlay = GigiFloatingOverlay()
    overlay.run()

if __name__ == "__main__":
    launch_overlay()
