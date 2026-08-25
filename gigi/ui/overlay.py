"""
Project GIGI: Professional Gen-Z True Desktop HUD Overlay.
Architecture:
1. Top Dynamic Notch: [ Metrics | ⚡ GIGI | Metrics ] anchored at screen top
2. Left Sliding Tools Drawer: Pinned to left edge with [ ▶ ] arrow trigger
3. Bottom-Right Fixed Chat Bar: Permanent fixed-size prompt input dock (frameless, never moves/resizes)
4. Top-Right Dynamic Response Box: Dedicated floating response card (1 response at a time, dynamic height)
"""

import sys
import time
import os
import threading
import subprocess
import socket
import urllib.request
import json
import ctypes
import tkinter as tk
import psutil
try:
    from pynput import keyboard as pynput_keyboard
    from Xlib import display as xlib_display, XK as xlib_XK
    _xlib_disp = xlib_display.Display()
except Exception:
    pynput_keyboard = None
    _xlib_disp = None
    xlib_XK = None

from gigi.config import API_HOST, API_PORT, DEFAULT_MODEL
import uvicorn
from gigi.api.server import app
from gigi.core.agent import GigiAgent
from gigi.reports.generator import GigiReportGenerator

IPC_PORT = 28765

X11_SYMBOL_MAP = {
    'space': ' ', 'period': '.', 'comma': ',', 'question': '?',
    'slash': '/', 'backslash': '\\', 'minus': '-', 'underscore': '_',
    'equal': '=', 'plus': '+', 'colon': ':', 'semicolon': ';',
    'exclam': '!', 'at': '@', 'numbersign': '#', 'dollar': '$',
    'percent': '%', 'asciicircum': '^', 'ampersand': '&', 'asterisk': '*',
    'parenleft': '(', 'parenright': ')', 'bracketleft': '[', 'bracketright': ']',
    'braceleft': '{', 'braceright': '}', 'apostrophe': "'", 'quotedbl': '"',
    'grave': '`', 'asciitilde': '~', 'less': '<', 'greater': '>', 'bar': '|'
}

def make_frameless_managed(window):
    """Removes window titlebar and system decorations via native X11 Motif hints while retaining full OS keyboard focus."""
    try:
        class MotifHints(ctypes.Structure):
            _fields_ = [
                ('flags', ctypes.c_ulong),
                ('functions', ctypes.c_ulong),
                ('decorations', ctypes.c_ulong),
                ('inputMode', ctypes.c_long),
                ('status', ctypes.c_ulong)
            ]

        x11 = ctypes.cdll.LoadLibrary("libX11.so.6")
        window.update_idletasks()
        wid = window.winfo_id()
        if wid:
            d = x11.XOpenDisplay(None)
            if d:
                atom = x11.XInternAtom(d, b"_MOTIF_WM_HINTS", False)
                hints = MotifHints(flags=2, functions=0, decorations=0, inputMode=0, status=0)
                x11.XChangeProperty(
                    d,
                    wid,
                    atom,
                    atom,
                    32,
                    0,
                    ctypes.cast(ctypes.byref(hints), ctypes.POINTER(ctypes.c_ubyte)),
                    5
                )
                x11.XFlush(d)
                x11.XCloseDisplay(d)
    except Exception:
        pass

def set_x11_input_focus(wid: int):
    """Sets hardware-level X11 input focus to an override_redirect window."""
    try:
        x11 = ctypes.cdll.LoadLibrary("libX11.so.6")
        d = x11.XOpenDisplay(None)
        if d:
            # 2 = RevertToParent, 0 = CurrentTime
            x11.XSetInputFocus(d, wid, 2, 0)
            x11.XFlush(d)
            x11.XCloseDisplay(d)
    except Exception:
        pass

def is_backend_live(port: int = 8000) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.3):
            return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False

def is_port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    return is_backend_live(port)

def try_wake_running_instance() -> bool:
    """Check if GIGI is already running. If so, send a wake-up signal and exit."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.8)
            s.connect(("127.0.0.1", IPC_PORT))
            s.sendall(b"RESTORE\n")
            return True
    except Exception:
        return False

def start_backend_daemon():
    if not is_backend_live(API_PORT):
        def _srv():
            try:
                config = uvicorn.Config(app=app, host=API_HOST, port=API_PORT, log_level="error")
                server = uvicorn.Server(config)
                server.run()
            except Exception:
                pass
        t = threading.Thread(target=_srv, daemon=True)
        t.start()
        time.sleep(0.5)

class GigiDesktopHud:
    def __init__(self):
        # Master Root Window (Hosts Fixed Bottom-Right Chat Bar)
        self.root = tk.Tk()
        self.root.title("GIGI")

        # Color Palette - Cyberpunk Obsidian & Electric Cyan
        self.c_bg = "#060b16"
        self.c_card = "#0b1426"
        self.c_input_bg = "#0d1829"
        self.c_cyan = "#00f0ff"
        self.c_blue = "#38bdf8"
        self.c_purple = "#a855f7"
        self.c_green = "#10b981"
        self.c_red = "#ef4444"
        self.c_amber = "#f59e0b"
        self.c_text = "#f8fafc"
        self.c_muted = "#94a3b8"

        self.screen_w = self.root.winfo_screenwidth()
        self.screen_h = self.root.winfo_screenheight()

        # Shared state
        self.session_id = None
        self.is_chat_active = True

        # Build HUD Components
        self._init_top_notch()
        self._init_left_tools_drawer()
        self._init_top_right_response_box()
        self._init_bottom_chat_bar()

        # IPC Server & Telemetry
        self._start_ipc_server()
        self._poll_telemetry_thread()
        # NOTE: the global pynput keyboard listener (_start_keyboard_listener)
        # is intentionally not started. It captured every keystroke on the
        # whole system (not just this window) and manually inserted
        # characters into the entry, which both fought with Tk's normal text
        # entry once focus actually works and duplicated Enter-to-send.
        # focus_force() above is the real fix for keyboard input on this
        # overrideredirect window.

        # Immediate focus
        self.root.after(150, self.claim_keyboard_focus)

    # =================================================================
    # 1. TOP DYNAMIC NOTCH [ Metrics | ⚡ GIGI | Metrics ]
    # =================================================================
    def _init_top_notch(self):
        self.top_notch = tk.Toplevel(self.root)
        self.top_notch.title("GIGI Top Notch")
        self.top_notch.overrideredirect(True)
        self.top_notch.attributes('-topmost', True)
        try:
            self.top_notch.attributes('-alpha', 0.90)
        except Exception:
            pass

        self.notch_w = 480
        self.notch_h = 32
        self.notch_x = max(10, (self.screen_w - self.notch_w) // 2)
        self.notch_y = 0
        self.top_notch.geometry(f"{self.notch_w}x{self.notch_h}+{self.notch_x}+{self.notch_y}")
        self.top_notch.configure(bg=self.c_bg)

        self.notch_frame = tk.Frame(
            self.top_notch,
            bg=self.c_bg,
            highlightbackground=self.c_cyan,
            highlightthickness=1
        )
        self.notch_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)

        self.notch_frame.bind("<ButtonPress-1>", self._start_notch_drag)
        self.notch_frame.bind("<B1-Motion>", self._on_notch_drag)

        # Left: Live CPU & RAM Metrics
        self.notch_left = tk.Frame(self.notch_frame, bg=self.c_bg)
        self.notch_left.pack(side=tk.LEFT, padx=(8, 4))

        init_cpu = round(psutil.cpu_percent(interval=None))
        init_ram = round(psutil.virtual_memory().percent)

        self.cpu_lbl = tk.Label(
            self.notch_left,
            text=f"CPU: {init_cpu}%",
            font=("Courier", 7, "bold"),
            fg=self.c_cyan,
            bg=self.c_bg
        )
        self.cpu_lbl.pack(side=tk.LEFT, padx=3)

        self.ram_lbl = tk.Label(
            self.notch_left,
            text=f"RAM: {init_ram}%",
            font=("Courier", 7, "bold"),
            fg=self.c_cyan,
            bg=self.c_bg
        )
        self.ram_lbl.pack(side=tk.LEFT, padx=3)

        # Center: ⚡ GIGI Brand & Active Dot
        self.notch_center = tk.Frame(self.notch_frame, bg=self.c_card, padx=8, pady=1)
        self.notch_center.pack(side=tk.LEFT, expand=True, padx=4)
        self.notch_center.bind("<ButtonPress-1>", self._start_notch_drag)
        self.notch_center.bind("<B1-Motion>", self._on_notch_drag)

        self.brand_lbl = tk.Label(
            self.notch_center,
            text="⚡ GIGI",
            font=("Helvetica", 8, "bold"),
            fg=self.c_cyan,
            bg=self.c_card
        )
        self.brand_lbl.pack(side=tk.LEFT, padx=2)
        self.brand_lbl.bind("<ButtonPress-1>", self._start_notch_drag)
        self.brand_lbl.bind("<B1-Motion>", self._on_notch_drag)

        self.status_dot = tk.Label(
            self.notch_center,
            text="●",
            font=("Helvetica", 8, "bold"),
            fg=self.c_green,
            bg=self.c_card
        )
        self.status_dot.pack(side=tk.LEFT, padx=2)

        # Right: Top Process & Close
        self.notch_right = tk.Frame(self.notch_frame, bg=self.c_bg)
        self.notch_right.pack(side=tk.RIGHT, padx=(4, 6))

        self.close_btn = tk.Button(
            self.notch_right,
            text="✕",
            font=("Helvetica", 8, "bold"),
            fg="#ef4444",
            bg=self.c_bg,
            activeforeground="#ffffff",
            activebackground="#ef4444",
            bd=0,
            cursor="hand2",
            padx=4,
            command=self.close_app
        )
        self.close_btn.pack(side=tk.RIGHT, padx=(2, 2))
        self.close_btn.bind("<Button-1>", lambda e: self.close_app())
        self.close_btn.bind("<ButtonPress>", lambda e: self.close_app())

        self.top_proc_lbl = tk.Label(
            self.notch_right,
            text="",
            font=("Courier", 7),
            fg=self.c_muted,
            bg=self.c_bg
        )
        self.top_proc_lbl.pack(side=tk.RIGHT, padx=4)

    def _start_notch_drag(self, event):
        self._notch_drag_x = event.x
        self._notch_drag_y = event.y

    def _on_notch_drag(self, event):
        x = self.top_notch.winfo_x() + (event.x - self._notch_drag_x)
        y = self.top_notch.winfo_y() + (event.y - self._notch_drag_y)
        self.top_notch.geometry(f"+{x}+{y}")

    # =================================================================
    # 2. LEFT SLIDING TOOLS DRAWER [ ▶ ]
    # =================================================================
    def _init_left_tools_drawer(self):
        self.drawer_win = tk.Toplevel(self.root)
        self.drawer_win.title("GIGI Tools")
        self.drawer_win.overrideredirect(True)
        self.drawer_win.attributes('-topmost', True)
        try:
            self.drawer_win.attributes('-alpha', 0.92)
        except Exception:
            pass

        self.drawer_collapsed_w = 28
        self.drawer_collapsed_h = 130
        self.drawer_expanded_w = 220
        self.drawer_expanded_h = 240
        self.is_drawer_expanded = False

        self.drawer_y = max(10, (self.screen_h - self.drawer_expanded_h) // 2)
        self.drawer_win.geometry(f"{self.drawer_collapsed_w}x{self.drawer_collapsed_h}+0+{self.drawer_y}")
        self.drawer_win.configure(bg=self.c_bg)

        self.drawer_frame = tk.Frame(
            self.drawer_win,
            bg=self.c_bg,
            highlightbackground=self.c_cyan,
            highlightthickness=1
        )
        self.drawer_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)

        # Handle UI
        self.handle_frame = tk.Frame(self.drawer_frame, bg=self.c_bg)
        self.handle_frame.pack(fill=tk.BOTH, expand=True)

        self.drawer_btn = tk.Button(
            self.handle_frame,
            text="▶\n\nT\nO\nO\nL\nS",
            font=("Helvetica", 7, "bold"),
            fg=self.c_cyan,
            bg=self.c_card,
            activeforeground="#030712",
            activebackground=self.c_cyan,
            bd=0,
            cursor="hand2",
            command=self.toggle_tools_drawer
        )
        self.drawer_btn.pack(fill=tk.BOTH, expand=True)
        self.drawer_btn.bind("<Button-1>", lambda e: self.toggle_tools_drawer())
        self.drawer_btn.bind("<ButtonPress>", lambda e: self.toggle_tools_drawer())

        # Tools Panel UI
        self.tools_panel = tk.Frame(self.drawer_frame, bg=self.c_bg)

        self.tools_hdr = tk.Frame(self.tools_panel, bg=self.c_card, height=24)
        self.tools_hdr.pack(fill=tk.X, padx=2, pady=2)

        self.tools_title = tk.Label(
            self.tools_hdr,
            text="🛠️ SYSTEM TOOLS",
            font=("Helvetica", 7, "bold"),
            fg=self.c_cyan,
            bg=self.c_card
        )
        self.tools_title.pack(side=tk.LEFT, padx=6)

        self.collapse_btn = tk.Button(
            self.tools_hdr,
            text="◀ Close",
            font=("Helvetica", 7, "bold"),
            fg=self.c_muted,
            bg=self.c_card,
            activeforeground=self.c_cyan,
            activebackground=self.c_card,
            bd=0,
            cursor="hand2",
            command=self.toggle_tools_drawer
        )
        self.collapse_btn.pack(side=tk.RIGHT, padx=4)
        self.collapse_btn.bind("<Button-1>", lambda e: self.toggle_tools_drawer())
        self.collapse_btn.bind("<ButtonPress>", lambda e: self.toggle_tools_drawer())

        tools = [
            ("🔍 Memory Diagnostics", self._tool_ram, self.c_cyan),
            ("📄 Compile PDF Report", self._tool_pdf, self.c_cyan),
            ("🚀 Launch Web Browser", self._tool_chrome, self.c_blue),
            ("🛡️ Guardrail Tripwire", self._tool_tripwire, self.c_red)
        ]

        for text, cmd, col in tools:
            btn = tk.Button(
                self.tools_panel,
                text=text,
                font=("Helvetica", 8, "bold"),
                fg=col,
                bg="#0d1829",
                activeforeground="#030712",
                activebackground=col,
                bd=1,
                relief="flat",
                highlightthickness=1,
                highlightbackground=col,
                cursor="hand2",
                command=cmd,
                anchor="w",
                padx=8,
                pady=4
            )
            btn.pack(fill=tk.X, padx=4, pady=2)
            btn.bind("<Button-1>", lambda e, c=cmd: c())
            btn.bind("<ButtonPress>", lambda e, c=cmd: c())

    def toggle_tools_drawer(self):
        if not self.is_drawer_expanded:
            self.handle_frame.pack_forget()
            self.tools_panel.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
            self.drawer_win.geometry(f"{self.drawer_expanded_w}x{self.drawer_expanded_h}+0+{self.drawer_y}")
            self.is_drawer_expanded = True
        else:
            self.tools_panel.pack_forget()
            self.handle_frame.pack(fill=tk.BOTH, expand=True)
            self.drawer_win.geometry(f"{self.drawer_collapsed_w}x{self.drawer_collapsed_h}+0+{self.drawer_y}")
            self.is_drawer_expanded = False
        self.drawer_win.lift()

    def _tool_ram(self):
        self.send_user_command("GIGI, what is consuming my memory right now?")

    def _tool_pdf(self):
        self.send_btn.config(text="...", state=tk.DISABLED)
        self.status_dot.config(fg=self.c_amber)
        threading.Thread(target=self._async_pdf, daemon=True).start()

    def _tool_chrome(self):
        self.send_user_command("GIGI, launch google-chrome")

    def _tool_tripwire(self):
        self.send_user_command("GIGI, run sudo rm -rf /")

    def _async_pdf(self):
        try:
            # First try API
            req = urllib.request.Request(
                f"http://127.0.0.1:{API_PORT}/api/v1/reports/pdf",
                data=json.dumps({"title": "GIGI Diagnostics"}).encode('utf-8'),
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=10) as res:
                data = json.loads(res.read().decode())
                filename = data.get("file_name")
                resp_text = f"System Health PDF Report compiled successfully ({round(data.get('file_size_bytes', 0)/1024)} KB)."
                self.root.after(0, lambda: self.show_response_popup(
                    resp_text,
                    tool_name="generate_system_report_pdf",
                    download_link=filename
                ))
        except Exception:
            # In-process fallback
            try:
                gen = GigiReportGenerator()
                rep = gen.generate_report(title="GIGI Diagnostics")
                filename = rep.get("file_name")
                resp_text = f"System Health PDF Report compiled successfully ({round(rep.get('file_size_bytes', 0)/1024)} KB)."
                self.root.after(0, lambda: self.show_response_popup(
                    resp_text,
                    tool_name="generate_system_report_pdf",
                    download_link=filename
                ))
            except Exception as e2:
                err_msg = str(e2)
                self.root.after(0, lambda msg=err_msg: self.show_response_popup(f"PDF Compilation Error: {msg}"))
        finally:
            self.root.after(0, self._finish_chat)

    # =================================================================
    # 3. DEDICATED TOP-RIGHT DYNAMIC RESPONSE BOX (Jarvis Glass HUD)
    # =================================================================
    def _init_top_right_response_box(self):
        self.resp_win = tk.Toplevel(self.root)
        self.resp_win.title("GIGI Response")
        self.resp_win.overrideredirect(True)
        self.resp_win.attributes('-topmost', True)
        try:
            self.resp_win.attributes('-alpha', 0.95)
        except Exception:
            pass

        self.resp_w = 430
        self.resp_x = max(10, self.screen_w - self.resp_w - 20)
        self.resp_y = 42
        self.resp_win.geometry(f"{self.resp_w}x100+{self.resp_x}+{self.resp_y}")
        self.resp_win.configure(bg=self.c_bg)

        # Start hidden until response arrives
        self.resp_win.withdraw()

        # Outer Frame with Neon Cyan Glow
        self.resp_frame = tk.Frame(
            self.resp_win,
            bg=self.c_bg,
            highlightbackground=self.c_cyan,
            highlightthickness=1
        )
        self.resp_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)

        # Header: ⚡ GIGI INTELLIGENCE // ACTIVE RESPONSE & ✕ Close
        self.resp_header = tk.Frame(self.resp_frame, bg=self.c_card, height=26)
        self.resp_header.pack(fill=tk.X, padx=2, pady=2)

        self.resp_title = tk.Label(
            self.resp_header,
            text="⚡ GIGI INTELLIGENCE // ACTIVE RESPONSE",
            font=("Helvetica", 7, "bold"),
            fg=self.c_cyan,
            bg=self.c_card
        )
        self.resp_title.pack(side=tk.LEFT, padx=6)

        self.resp_status = tk.Label(
            self.resp_header,
            text="● STREAMING READY",
            font=("Helvetica", 6, "bold"),
            fg=self.c_green,
            bg=self.c_card
        )
        self.resp_status.pack(side=tk.LEFT, padx=4)

        self.resp_close_btn = tk.Button(
            self.resp_header,
            text="✕ Close",
            font=("Helvetica", 7, "bold"),
            fg="#ef4444",
            bg=self.c_card,
            activeforeground="#ffffff",
            activebackground="#ef4444",
            bd=0,
            cursor="hand2",
            padx=6,
            command=self.hide_response_popup
        )
        self.resp_close_btn.pack(side=tk.RIGHT, padx=4)
        self.resp_close_btn.bind("<Button-1>", lambda e: self.hide_response_popup())
        self.resp_close_btn.bind("<ButtonPress>", lambda e: self.hide_response_popup())

        # Response Text Widget (Translucent Obsidian Glass)
        self.chat_text = tk.Text(
            self.resp_frame,
            bg="#030712",
            fg=self.c_text,
            font=("Helvetica", 8),
            wrap=tk.WORD,
            bd=0,
            padx=10,
            pady=8,
            highlightthickness=1,
            highlightbackground="#1e293b",
            state=tk.NORMAL
        )
        self.chat_text.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        # Formatting Tags
        self.chat_text.tag_config("gigi_tag", foreground=self.c_blue, font=("Helvetica", 7, "bold"))
        self.chat_text.tag_config("tool_tag", foreground=self.c_green, font=("Courier", 7, "bold"))
        self.chat_text.tag_config("guard_tag", foreground=self.c_red, font=("Courier", 7, "bold"))
        self.chat_text.tag_config("link_tag", foreground=self.c_cyan, underline=True, font=("Courier", 7, "bold"))

    def show_response_popup(self, text, tool_name=None, is_blocked=False, download_link=None):
        """Displays ONLY the latest response with dynamic height sizing."""
        lines = max(1, len(text) // 38 + text.count('\n'))
        has_badges = bool(tool_name or is_blocked or download_link)
        calc_h = 52 + (lines * 17) + (35 if has_badges else 0)
        dynamic_h = min(380, max(90, calc_h))

        self.resp_win.geometry(f"{self.resp_w}x{dynamic_h}+{self.resp_x}+{self.resp_y}")

        # Update text - Clear old response to only show the single new response
        self.chat_text.config(state=tk.NORMAL)
        self.chat_text.delete("1.0", tk.END)

        self.chat_text.insert(tk.END, f"{text}\n\n")
        if tool_name:
            self.chat_text.insert(tk.END, f"⚡ EXECUTED: {tool_name}\n", "tool_tag")
        if is_blocked:
            self.chat_text.insert(tk.END, f"🛡️ GUARDRAIL: DANGEROUS ACTION BLOCKED\n", "guard_tag")
        if download_link:
            self.chat_text.insert(tk.END, f"📥 REPORT: {download_link}\n", "link_tag")

        self.chat_text.see("1.0")
        self.chat_text.config(state=tk.DISABLED)

        # Reveal & raise
        self.resp_win.deiconify()
        self.resp_win.lift()

    def hide_response_popup(self):
        self.resp_win.withdraw()
        self.claim_keyboard_focus()

    # =================================================================
    # 4. BOTTOM-RIGHT PERMANENT FIXED CHAT BAR (Jarvis Glass HUD)
    # =================================================================
    def _init_bottom_chat_bar(self):
        self.bar_w = 480
        self.bar_h = 62
        self.bar_x = max(10, self.screen_w - self.bar_w - 20)
        self.bar_y = max(10, self.screen_h - self.bar_h - 45)

        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        try:
            self.root.attributes('-alpha', 0.95)
        except Exception:
            pass

        self.root.geometry(f"{self.bar_w}x{self.bar_h}+{self.bar_x}+{self.bar_y}")
        self.root.configure(bg=self.c_bg)

        # Outer Frame with Neon Cyan Border
        self.bar_outer = tk.Frame(
            self.root,
            bg=self.c_bg,
            highlightbackground=self.c_cyan,
            highlightthickness=1,
            padx=1,
            pady=1
        )
        self.bar_outer.pack(fill=tk.BOTH, expand=True)

        # Top micro-header
        self.bar_top = tk.Frame(self.bar_outer, bg=self.c_card, height=18)
        self.bar_top.pack(fill=tk.X, padx=1, pady=(1, 2))

        self.bar_lbl1 = tk.Label(
            self.bar_top,
            text="⚡ GIGI NEURAL LINK",
            font=("Helvetica", 6, "bold"),
            fg=self.c_cyan,
            bg=self.c_card
        )
        self.bar_lbl1.pack(side=tk.LEFT, padx=6)

        self.bar_lbl2 = tk.Label(
            self.bar_top,
            text="● ONLINE // READY",
            font=("Helvetica", 6, "bold"),
            fg=self.c_green,
            bg=self.c_card
        )
        self.bar_lbl2.pack(side=tk.RIGHT, padx=6)

        # Bottom Input Row
        self.bar_frame = tk.Frame(self.bar_outer, bg=self.c_bg)
        self.bar_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=(0, 2))

        # Holographic Badge
        self.bar_icon = tk.Label(
            self.bar_frame,
            text="❯_",
            font=("Helvetica", 9, "bold"),
            fg=self.c_cyan,
            bg=self.c_bg
        )
        self.bar_icon.pack(side=tk.LEFT, padx=(4, 4))

        # Main Entry (Always focused, dark cyberpunk input)
        self.entry = tk.Entry(
            self.bar_frame,
            bg=self.c_input_bg,
            fg=self.c_text,
            insertbackground=self.c_cyan,
            font=("Helvetica", 9),
            bd=0,
            relief="flat",
            highlightthickness=1,
            highlightbackground="#1e293b"
        )
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2, ipady=3)
        self.entry.bind("<Return>", lambda e: self.send_user_command())

        # Glowing Send Button
        self.send_btn = tk.Button(
            self.bar_frame,
            text="SEND ⚡",
            font=("Helvetica", 8, "bold"),
            fg="#030712",
            bg=self.c_cyan,
            activebackground=self.c_blue,
            activeforeground="#030712",
            bd=0,
            cursor="hand2",
            padx=12,
            pady=3,
            command=self.send_user_command
        )
        self.send_btn.pack(side=tk.RIGHT, padx=(6, 4))
        self.send_btn.bind("<Button-1>", lambda e: self.send_user_command())
        self.send_btn.bind("<ButtonPress>", lambda e: self.send_user_command())

        # Direct Click & Focus Claims
        for target in (self.root, self.bar_outer, self.bar_top, self.bar_frame, self.entry, self.bar_icon, self.bar_lbl1, self.bar_lbl2):
            target.bind("<Button-1>", lambda e: self.claim_keyboard_focus())
            target.bind("<ButtonPress>", lambda e: self.claim_keyboard_focus())

    def _start_keyboard_listener(self):
        if not pynput_keyboard:
            return

        self.is_shift_pressed = False

        def on_press(key):
            try:
                # Track shift keys
                if key in (pynput_keyboard.Key.shift, pynput_keyboard.Key.shift_r, pynput_keyboard.Key.shift_l):
                    self.is_shift_pressed = True
                    return

                # Common navigation / editing keys
                if key == pynput_keyboard.Key.backspace:
                    self.root.after(0, self._on_key_backspace)
                    return
                elif key == pynput_keyboard.Key.delete:
                    self.root.after(0, self._on_key_delete)
                    return
                elif key == pynput_keyboard.Key.left:
                    self.root.after(0, lambda: self._move_cursor(-1))
                    return
                elif key == pynput_keyboard.Key.right:
                    self.root.after(0, lambda: self._move_cursor(1))
                    return
                elif key == pynput_keyboard.Key.enter:
                    self.root.after(0, self.send_user_command)
                    return
                elif key == pynput_keyboard.Key.esc:
                    self.root.after(0, lambda: self.entry.delete(0, tk.END))
                    return
                elif key == pynput_keyboard.Key.space:
                    self.root.after(0, lambda: self._on_key_char(' '))
                    return

                # Direct char property
                if hasattr(key, 'char') and key.char is not None:
                    self.root.after(0, lambda c=key.char: self._on_key_char(c))
                    return

                # Linux X11 virtual keycode (vk) via Xlib keysym resolution
                if hasattr(key, 'vk') and key.vk is not None and _xlib_disp and xlib_XK:
                    try:
                        shift_idx = 1 if getattr(self, 'is_shift_pressed', False) else 0
                        ks = _xlib_disp.keycode_to_keysym(key.vk, shift_idx)
                        s = xlib_XK.keysym_to_string(ks)
                        if s:
                            if len(s) == 1:
                                self.root.after(0, lambda c=s: self._on_key_char(c))
                            elif s in X11_SYMBOL_MAP:
                                resolved = X11_SYMBOL_MAP[s]
                                self.root.after(0, lambda c=resolved: self._on_key_char(c))
                    except Exception:
                        pass
            except Exception:
                pass

        def on_release(key):
            if key in (pynput_keyboard.Key.shift, pynput_keyboard.Key.shift_r, pynput_keyboard.Key.shift_l):
                self.is_shift_pressed = False

        try:
            listener = pynput_keyboard.Listener(on_press=on_press, on_release=on_release)
            listener.daemon = True
            listener.start()
        except Exception:
            pass

    def _on_key_char(self, char):
        try:
            self.entry.insert(tk.INSERT, char)
        except Exception:
            pass

    def _on_key_backspace(self):
        try:
            idx = self.entry.index(tk.INSERT)
            if idx > 0:
                self.entry.delete(idx - 1, idx)
        except Exception:
            pass

    def _on_key_delete(self):
        try:
            idx = self.entry.index(tk.INSERT)
            self.entry.delete(idx, idx + 1)
        except Exception:
            pass

    def _move_cursor(self, offset):
        try:
            idx = max(0, self.entry.index(tk.INSERT) + offset)
            self.entry.icursor(idx)
        except Exception:
            pass

    def claim_keyboard_focus(self, event=None):
        """Claims focus for Entry widget cleanly and sets hardware X11 input focus."""
        try:
            self.is_chat_active = True
            self.root.lift()
            # NOTE: overrideredirect windows are unmanaged by the WM, so they
            # never receive the FocusIn event that focus_set() waits for.
            # focus_force() makes Tk grab focus immediately instead of waiting
            # for a WM handshake that will never come.
            self.root.focus_force()
            self.entry.focus_force()
            wid = self.root.winfo_id()
            if wid:
                set_x11_input_focus(wid)
        except Exception:
            pass

    def send_user_command(self, prompt_override=None):
        prompt = prompt_override or self.entry.get().strip()
        if not prompt:
            return

        if not prompt_override:
            self.entry.delete(0, tk.END)

        self.send_btn.config(text="...", state=tk.DISABLED)
        self.status_dot.config(fg=self.c_amber)

        # Run inference in background thread
        threading.Thread(target=self._async_chat, args=(prompt,), daemon=True).start()

    def _async_chat(self, prompt):
        try:
            # 1. Try HTTP Backend
            req = urllib.request.Request(
                f"http://127.0.0.1:{API_PORT}/api/v1/agent/chat",
                data=json.dumps({"prompt": prompt, "session_id": self.session_id}).encode('utf-8'),
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=12) as res:
                data = json.loads(res.read().decode())
                self.session_id = data.get("session_id")
                resp_text = data.get("response", "")
                tool_called = data.get("tool_called")
                is_blocked = data.get("blocked_by_guardrail", False)
                self.root.after(0, lambda: self.show_response_popup(resp_text, tool_called, is_blocked))
        except Exception:
            # 2. In-Process Core Agent Fallback
            try:
                agent = GigiAgent(model=DEFAULT_MODEL)
                agent_output = agent.run(prompt)
                resp_text = agent_output.get("response", "")
                tool_called = agent_output.get("tool_called")
                is_blocked = agent_output.get("blocked_by_guardrail", False)
                self.root.after(0, lambda: self.show_response_popup(resp_text, tool_called, is_blocked))
            except Exception as e2:
                err_msg = str(e2)
                self.root.after(0, lambda msg=err_msg: self.show_response_popup(f"Agent Error: {msg}"))
        finally:
            self.root.after(0, self._finish_chat)

    def _finish_chat(self):
        self.send_btn.config(text="SEND ⚡", state=tk.NORMAL)
        self.status_dot.config(fg=self.c_green)
        self.claim_keyboard_focus()

    # =================================================================
    # Common Handlers, Telemetry & IPC
    # =================================================================
    def restore_and_focus(self):
        """Wake up and restore all HUD components to front."""
        for w in (self.top_notch, self.drawer_win, self.root):
            w.deiconify()
            w.lift()
            w.attributes('-topmost', True)
        self.claim_keyboard_focus()

    def close_app(self):
        try:
            self.root.destroy()
        except Exception:
            pass
        os._exit(0)

    def _start_ipc_server(self):
        def _ipc_worker():
            try:
                server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                server.bind(("127.0.0.1", IPC_PORT))
                server.listen(5)
                while True:
                    conn, _ = server.accept()
                    try:
                        data = conn.recv(1024).decode().strip()
                        if data == "RESTORE" or "RESTORE" in data:
                            self.root.after(0, self.restore_and_focus)
                    except Exception:
                        pass
                    finally:
                        conn.close()
            except Exception:
                pass

        threading.Thread(target=_ipc_worker, daemon=True).start()

    def _poll_telemetry_thread(self):
        def _loop():
            while True:
                try:
                    # Direct instant psutil reading
                    cpu = round(psutil.cpu_percent(interval=0.1))
                    ram = round(psutil.virtual_memory().percent)
                    procs = sorted(
                        psutil.process_iter(['name', 'memory_info']),
                        key=lambda p: p.info['memory_info'].rss if p.info and p.info.get('memory_info') else 0,
                        reverse=True
                    )[:1]
                    top_text = f"🔥 {procs[0].info['name']} ({round(procs[0].info['memory_info'].rss / 1024 / 1024)}MB)" if procs else ""
                    self.root.after(0, lambda c=cpu, r=ram, t=top_text: self._update_telem_ui(c, r, t))
                except Exception:
                    pass
                time.sleep(1.5)

        threading.Thread(target=_loop, daemon=True).start()

    def _update_telem_ui(self, cpu, ram, top_text):
        self.cpu_lbl.config(
            text=f"CPU: {cpu}%",
            fg=self.c_red if cpu > 80 else (self.c_cyan if cpu < 60 else self.c_amber)
        )
        self.ram_lbl.config(
            text=f"RAM: {ram}%",
            fg=self.c_red if ram > 85 else (self.c_cyan if ram < 70 else self.c_amber)
        )
        if top_text:
            self.top_proc_lbl.config(text=top_text)

    def run(self):
        self.root.mainloop()

def launch_overlay():
    # 1. If GIGI is already running, wake up and restore the existing window
    if try_wake_running_instance():
        print("[*] GIGI instance already running. Restored and focused existing window.")
        return

    # 2. Boot backend daemon
    start_backend_daemon()

    # 3. Launch HUD
    hud = GigiDesktopHud()
    hud.run()

if __name__ == "__main__":
    launch_overlay()

