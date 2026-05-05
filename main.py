import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import time
import injector

# ═══════════════════════════════════════════════════════════════
#  CYBERPUNK THEME CONSTANTS
# ═══════════════════════════════════════════════════════════════
BG_DARK      = "#0a0a0f"
BG_PANEL     = "#111119"
BG_CARD      = "#16161f"
BG_INPUT     = "#1a1a28"
NEON_CYAN    = "#00f0ff"
NEON_PINK    = "#ff0090"
NEON_PURPLE  = "#b000ff"
NEON_GREEN   = "#39ff14"
NEON_YELLOW  = "#ffe600"
TEXT_DIM     = "#555577"
TEXT_LIGHT   = "#c0c0dd"
TEXT_WHITE   = "#eeeeff"
BORDER_GLOW  = "#00f0ff"

FONT_TITLE   = ("Consolas", 22, "bold")
FONT_SUB     = ("Consolas", 10)
FONT_LABEL   = ("Segoe UI", 9)
FONT_BTN     = ("Consolas", 11, "bold")
FONT_LOG     = ("Consolas", 9)
FONT_BADGE   = ("Consolas", 8, "bold")
FONT_HEADER  = ("Consolas", 12, "bold")


class CyberpunkApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TUNNEL//MASTER v2.0 — Cyberpunk Edition")
        self.root.geometry("720x880")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(False, False)

        self.tunnel = None
        self.connected = False
        self.anim_id = None

        self._setup_styles()
        self._build_ui()
        self._start_scanline_anim()

    # ─── Styles ───────────────────────────────────────────────
    def _setup_styles(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("Cyber.TEntry", fieldbackground=BG_INPUT, foreground=NEON_CYAN,
                     bordercolor=NEON_CYAN, insertcolor=NEON_CYAN)
        s.configure("Cyber.TCombobox", fieldbackground=BG_INPUT, foreground=NEON_CYAN,
                     bordercolor=NEON_CYAN, arrowcolor=NEON_CYAN, selectbackground=BG_CARD)
        s.map("Cyber.TCombobox", fieldbackground=[("readonly", BG_INPUT)],
              foreground=[("readonly", NEON_CYAN)])

    # ─── UI Construction ──────────────────────────────────────
    def _build_ui(self):
        # Scanline overlay canvas (sits behind everything for effect)
        self.scanline_canvas = tk.Canvas(self.root, bg=BG_DARK, highlightthickness=0,
                                         width=720, height=880)
        self.scanline_canvas.place(x=0, y=0)

        # Main container
        main = tk.Frame(self.root, bg=BG_DARK)
        main.place(x=0, y=0, relwidth=1, relheight=1)

        # ── HEADER ──
        hdr = tk.Frame(main, bg=BG_DARK)
        hdr.pack(fill="x", padx=20, pady=(15, 5))

        # Glitch-style title
        tk.Label(hdr, text="TUNNEL//MASTER", font=FONT_TITLE,
                 fg=NEON_CYAN, bg=BG_DARK).pack(side="left")
        tk.Label(hdr, text=" v2.0", font=("Consolas", 12),
                 fg=NEON_PINK, bg=BG_DARK).pack(side="left", anchor="s", pady=(0, 4))

        # Status indicator (right side)
        self.status_frame = tk.Frame(hdr, bg=BG_DARK)
        self.status_frame.pack(side="right")
        self.status_dot = tk.Canvas(self.status_frame, width=12, height=12,
                                     bg=BG_DARK, highlightthickness=0)
        self.status_dot.pack(side="left", padx=(0, 5))
        self.status_dot.create_oval(2, 2, 10, 10, fill="#ff3333", outline="#ff3333", tags="dot")
        self.status_label = tk.Label(self.status_frame, text="DISCONNECTED",
                                      font=FONT_BADGE, fg="#ff3333", bg=BG_DARK)
        self.status_label.pack(side="left")

        # Separator line
        tk.Frame(main, bg=NEON_CYAN, height=1).pack(fill="x", padx=20, pady=5)

        # ── PROTOCOL BADGES ──
        badge_row = tk.Frame(main, bg=BG_DARK)
        badge_row.pack(fill="x", padx=20, pady=5)
        tk.Label(badge_row, text="[ PROTOCOLS ]", font=FONT_BADGE,
                 fg=TEXT_DIM, bg=BG_DARK).pack(side="left", padx=(0, 8))
        protocols = [
            ("SSH", NEON_CYAN), ("SSL/TLS", NEON_GREEN),
            ("Shadowsocks", NEON_PURPLE), ("V2Ray", NEON_PINK), ("DNS", NEON_YELLOW)
        ]
        for name, color in protocols:
            f = tk.Frame(badge_row, bg=color, padx=1, pady=1)
            f.pack(side="left", padx=2)
            tk.Label(f, text=f" {name} ", font=("Consolas", 7, "bold"),
                     fg=BG_DARK, bg=color).pack()

        # ── IMPORT BUTTON ──
        self.import_btn = tk.Button(main, text="⟐  IMPORT .EHI CONFIG  ⟐",
                                     command=self.import_config,
                                     font=FONT_BADGE, fg=NEON_CYAN, bg=BG_CARD,
                                     activeforeground=BG_DARK, activebackground=NEON_CYAN,
                                     relief="flat", bd=0, cursor="hand2", pady=4)
        self.import_btn.pack(pady=8)

        # ── PROTOCOL SELECTOR ──
        sel_frame = tk.Frame(main, bg=BG_DARK)
        sel_frame.pack(fill="x", padx=20, pady=5)
        tk.Label(sel_frame, text="TUNNEL METHOD ▸", font=FONT_BADGE,
                 fg=TEXT_DIM, bg=BG_DARK).pack(side="left")
        self.proto_var = tk.StringVar(value="SSH")
        self.proto_select = ttk.Combobox(sel_frame, textvariable=self.proto_var,
                                          values=["SSH", "SSL/TLS", "Shadowsocks", "V2Ray", "DNS Tunnel"],
                                          state="readonly", style="Cyber.TCombobox", width=20)
        self.proto_select.pack(side="left", padx=10)
        self.proto_select.bind("<<ComboboxSelected>>", self.on_protocol_change)

        # ── SETTINGS CARD ──
        self.card_outer = tk.Frame(main, bg=NEON_CYAN, padx=1, pady=1)
        self.card_outer.pack(fill="x", padx=20, pady=8)
        self.settings_frame = tk.Frame(self.card_outer, bg=BG_CARD, padx=12, pady=10)
        self.settings_frame.pack(fill="x")
        self.setup_ssh_ui()

        # ── PAYLOAD CARD ──
        pay_outer = tk.Frame(main, bg=NEON_PINK, padx=1, pady=1)
        pay_outer.pack(fill="x", padx=20, pady=5)
        pay_card = tk.Frame(pay_outer, bg=BG_CARD, padx=12, pady=10)
        pay_card.pack(fill="x")

        tk.Label(pay_card, text="◈ PAYLOAD INJECTION", font=FONT_BADGE,
                 fg=NEON_PINK, bg=BG_CARD).pack(anchor="w")
        self.payload_entry = tk.Text(pay_card, height=3, bg=BG_INPUT, fg=NEON_GREEN,
                                      insertbackground=NEON_GREEN, font=FONT_LOG,
                                      relief="flat", bd=0, padx=8, pady=6)
        self.payload_entry.pack(fill="x", pady=(5, 8))
        self.payload_entry.insert("1.0", "GET / HTTP/1.1[crlf]Host: hutch.lk[crlf]Connection: Keep-Alive[crlf][crlf]")

        port_row = tk.Frame(pay_card, bg=BG_CARD)
        port_row.pack(fill="x")
        tk.Label(port_row, text="LOCAL PORT ▸", font=FONT_BADGE, fg=TEXT_DIM, bg=BG_CARD).pack(side="left")
        self.lport_entry = ttk.Entry(port_row, width=8, style="Cyber.TEntry")
        self.lport_entry.pack(side="left", padx=5)
        self.lport_entry.insert(0, "8080")

        # ── ACTION BUTTONS ──
        btn_frame = tk.Frame(main, bg=BG_DARK)
        btn_frame.pack(pady=12)

        self.start_btn = tk.Button(btn_frame, text="▶  C O N N E C T",
                                    command=self.start_tunnel,
                                    font=FONT_BTN, fg=BG_DARK, bg=NEON_CYAN,
                                    activeforeground=BG_DARK, activebackground="#00d4e0",
                                    relief="flat", bd=0, width=22, pady=6, cursor="hand2")
        self.start_btn.pack(side="left", padx=8)

        self.stop_btn = tk.Button(btn_frame, text="■  D I S C O N N E C T",
                                   command=self.stop_tunnel, state="disabled",
                                   font=FONT_BTN, fg="white", bg="#333344",
                                   activeforeground="white", activebackground=NEON_PINK,
                                   relief="flat", bd=0, width=22, pady=6, cursor="hand2")
        self.stop_btn.pack(side="left", padx=8)

        # ── LOGS ──
        log_outer = tk.Frame(main, bg=NEON_GREEN, padx=1, pady=1)
        log_outer.pack(fill="both", padx=20, pady=(5, 10), expand=True)
        log_card = tk.Frame(log_outer, bg="#050510")
        log_card.pack(fill="both", expand=True)

        tk.Label(log_card, text="◈ SYSTEM LOG", font=FONT_BADGE,
                 fg=NEON_GREEN, bg="#050510").pack(anchor="w", padx=8, pady=(5, 0))
        self.log_area = scrolledtext.ScrolledText(log_card, height=10, bg="#050510",
                                                    fg=NEON_GREEN, font=FONT_LOG,
                                                    relief="flat", bd=0, padx=8, pady=4,
                                                    insertbackground=NEON_GREEN)
        self.log_area.pack(fill="both", expand=True)
        # Tag configs for colored log lines
        self.log_area.tag_config("info", foreground=NEON_CYAN)
        self.log_area.tag_config("warn", foreground=NEON_YELLOW)
        self.log_area.tag_config("error", foreground=NEON_PINK)
        self.log_area.tag_config("ok", foreground=NEON_GREEN)

        # Footer
        tk.Label(main, text="─── TUNNEL//MASTER © 2026 ── Cyberpunk Edition ───",
                 font=("Consolas", 7), fg=TEXT_DIM, bg=BG_DARK).pack(pady=(0, 8))

        # Initial log
        self._log_styled("TUNNEL//MASTER v2.0 initialized.", "info")
        self._log_styled("System ready. Select protocol and connect.", "ok")

    # ─── Scanline Animation ───────────────────────────────────
    def _start_scanline_anim(self):
        """Creates subtle moving scanlines for cyberpunk effect"""
        self.scan_y = 0
        self._animate_scanline()

    def _animate_scanline(self):
        c = self.scanline_canvas
        c.delete("scanline")
        # Draw a faint horizontal line that scrolls down
        c.create_line(0, self.scan_y, 720, self.scan_y,
                      fill="#00f0ff", width=1, stipple="gray12", tags="scanline")
        c.create_line(0, self.scan_y + 3, 720, self.scan_y + 3,
                      fill="#00f0ff", width=1, stipple="gray25", tags="scanline")
        self.scan_y = (self.scan_y + 2) % 880
        self.anim_id = self.root.after(50, self._animate_scanline)

    # ─── Protocol UI Switching ────────────────────────────────
    def on_protocol_change(self, event=None):
        for w in self.settings_frame.winfo_children():
            w.destroy()
        proto = self.proto_var.get()
        self._log_styled(f"Protocol switched to: {proto}", "info")
        if proto == "SSH":
            self.card_outer.config(bg=NEON_CYAN)
            self.setup_ssh_ui()
        elif proto == "SSL/TLS":
            self.card_outer.config(bg=NEON_GREEN)
            self.setup_ssl_ui()
        elif proto == "Shadowsocks":
            self.card_outer.config(bg=NEON_PURPLE)
            self.setup_ss_ui()
        elif proto == "V2Ray":
            self.card_outer.config(bg=NEON_PINK)
            self.setup_v2ray_ui()
        else:
            self.card_outer.config(bg=NEON_YELLOW)
            self.setup_dns_ui()

    def _make_label(self, parent, text):
        return tk.Label(parent, text=text, font=FONT_LABEL, fg=TEXT_LIGHT, bg=BG_CARD)

    def _make_entry(self, parent, width=25, show=None):
        e = tk.Entry(parent, width=width, font=FONT_LOG, fg=NEON_CYAN, bg=BG_INPUT,
                     insertbackground=NEON_CYAN, relief="flat", bd=0, show=show)
        return e

    def setup_ssh_ui(self):
        tk.Label(self.settings_frame, text="◈ SSH TUNNEL", font=FONT_BADGE,
                 fg=NEON_CYAN, bg=BG_CARD).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))
        self._make_label(self.settings_frame, "HOST").grid(row=1, column=0, sticky="w", padx=3)
        self.host_entry = self._make_entry(self.settings_frame, 22)
        self.host_entry.grid(row=1, column=1, pady=3, padx=3)
        self.host_entry.insert(0, "sg-1.sshstores.net")

        self._make_label(self.settings_frame, "PORT").grid(row=1, column=2, sticky="w", padx=3)
        self.port_entry = self._make_entry(self.settings_frame, 8)
        self.port_entry.grid(row=1, column=3, pady=3, padx=3)
        self.port_entry.insert(0, "22")

        self._make_label(self.settings_frame, "USER").grid(row=2, column=0, sticky="w", padx=3)
        self.user_entry = self._make_entry(self.settings_frame, 22)
        self.user_entry.grid(row=2, column=1, pady=3, padx=3)

        self._make_label(self.settings_frame, "PASS").grid(row=2, column=2, sticky="w", padx=3)
        self.pass_entry = self._make_entry(self.settings_frame, 18, show="●")
        self.pass_entry.grid(row=2, column=3, pady=3, padx=3)

    def setup_ssl_ui(self):
        tk.Label(self.settings_frame, text="◈ SSL/TLS STUNNEL", font=FONT_BADGE,
                 fg=NEON_GREEN, bg=BG_CARD).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))
        self._make_label(self.settings_frame, "SNI HOST").grid(row=1, column=0, sticky="w", padx=3)
        self.sni_entry = self._make_entry(self.settings_frame, 30)
        self.sni_entry.grid(row=1, column=1, pady=3, padx=3)
        self.sni_entry.insert(0, "hutch.lk")

        self._make_label(self.settings_frame, "PORT").grid(row=1, column=2, sticky="w", padx=3)
        self.ssl_port_entry = self._make_entry(self.settings_frame, 8)
        self.ssl_port_entry.grid(row=1, column=3, pady=3, padx=3)
        self.ssl_port_entry.insert(0, "443")

    def setup_ss_ui(self):
        tk.Label(self.settings_frame, text="◈ SHADOWSOCKS", font=FONT_BADGE,
                 fg=NEON_PURPLE, bg=BG_CARD).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))
        self._make_label(self.settings_frame, "SERVER").grid(row=1, column=0, sticky="w", padx=3)
        self.ss_host = self._make_entry(self.settings_frame, 30)
        self.ss_host.grid(row=1, column=1, pady=3, padx=3)

        self._make_label(self.settings_frame, "PORT").grid(row=1, column=2, sticky="w", padx=3)
        self.ss_port = self._make_entry(self.settings_frame, 8)
        self.ss_port.grid(row=1, column=3, pady=3, padx=3)
        self.ss_port.insert(0, "8388")

        self._make_label(self.settings_frame, "PASSWORD").grid(row=2, column=0, sticky="w", padx=3)
        self.ss_pass = self._make_entry(self.settings_frame, 22, show="●")
        self.ss_pass.grid(row=2, column=1, pady=3, padx=3)

        self._make_label(self.settings_frame, "ENCRYPT").grid(row=2, column=2, sticky="w", padx=3)
        self.ss_method = ttk.Combobox(self.settings_frame, values=[
            "aes-256-gcm", "aes-128-gcm", "chacha20-ietf-poly1305"
        ], state="readonly", style="Cyber.TCombobox", width=20)
        self.ss_method.grid(row=2, column=3, pady=3, padx=3)
        self.ss_method.set("aes-256-gcm")

    def setup_v2ray_ui(self):
        tk.Label(self.settings_frame, text="◈ V2RAY / VMESS", font=FONT_BADGE,
                 fg=NEON_PINK, bg=BG_CARD).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))
        self._make_label(self.settings_frame, "ADDRESS").grid(row=1, column=0, sticky="w", padx=3)
        self.v2_addr = self._make_entry(self.settings_frame, 30)
        self.v2_addr.grid(row=1, column=1, pady=3, padx=3)

        self._make_label(self.settings_frame, "PORT").grid(row=1, column=2, sticky="w", padx=3)
        self.v2_port = self._make_entry(self.settings_frame, 8)
        self.v2_port.grid(row=1, column=3, pady=3, padx=3)
        self.v2_port.insert(0, "443")

        self._make_label(self.settings_frame, "UUID").grid(row=2, column=0, sticky="w", padx=3)
        self.v2_uuid = self._make_entry(self.settings_frame, 40)
        self.v2_uuid.grid(row=2, column=1, columnspan=3, pady=3, padx=3, sticky="w")

        self._make_label(self.settings_frame, "NETWORK").grid(row=3, column=0, sticky="w", padx=3)
        self.v2_net = ttk.Combobox(self.settings_frame, values=["ws", "tcp", "grpc", "kcp"],
                                    state="readonly", style="Cyber.TCombobox", width=10)
        self.v2_net.grid(row=3, column=1, pady=3, padx=3, sticky="w")
        self.v2_net.set("ws")

        self._make_label(self.settings_frame, "PATH").grid(row=3, column=2, sticky="w", padx=3)
        self.v2_path = self._make_entry(self.settings_frame, 18)
        self.v2_path.grid(row=3, column=3, pady=3, padx=3)
        self.v2_path.insert(0, "/")

    def setup_dns_ui(self):
        tk.Label(self.settings_frame, text="◈ DNS TUNNEL", font=FONT_BADGE,
                 fg=NEON_YELLOW, bg=BG_CARD).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))
        self._make_label(self.settings_frame, "DNS SERVER").grid(row=1, column=0, sticky="w", padx=3)
        self.dns_server = self._make_entry(self.settings_frame, 30)
        self.dns_server.grid(row=1, column=1, pady=3, padx=3)
        self.dns_server.insert(0, "8.8.8.8")

        self._make_label(self.settings_frame, "DOMAIN").grid(row=2, column=0, sticky="w", padx=3)
        self.dns_domain = self._make_entry(self.settings_frame, 30)
        self.dns_domain.grid(row=2, column=1, pady=3, padx=3)

    # ─── Logging ──────────────────────────────────────────────
    def _log_styled(self, msg, tag="ok"):
        timestamp = time.strftime("%H:%M:%S")
        prefix = {"info": "ℹ", "warn": "⚠", "error": "✖", "ok": "▸"}.get(tag, "▸")
        self.log_area.insert(tk.END, f"[{timestamp}] {prefix} {msg}\n", tag)
        self.log_area.see(tk.END)

    def log(self, msg):
        self._log_styled(msg, "ok")

    # ─── Connection ───────────────────────────────────────────
    def _set_connected(self, state):
        self.connected = state
        if state:
            self.status_dot.itemconfig("dot", fill=NEON_GREEN, outline=NEON_GREEN)
            self.status_label.config(text="CONNECTED", fg=NEON_GREEN)
            self.start_btn.config(state="disabled", bg="#333344")
            self.stop_btn.config(state="normal", bg=NEON_PINK)
        else:
            self.status_dot.itemconfig("dot", fill="#ff3333", outline="#ff3333")
            self.status_label.config(text="DISCONNECTED", fg="#ff3333")
            self.start_btn.config(state="normal", bg=NEON_CYAN)
            self.stop_btn.config(state="disabled", bg="#333344")

    def start_tunnel(self):
        proto = self.proto_var.get()
        payload = self.payload_entry.get("1.0", tk.END).strip()
        lport = int(self.lport_entry.get())

        self._log_styled(f"Initializing {proto} tunnel...", "info")

        if proto == "SSH":
            host = self.host_entry.get()
            user = self.user_entry.get()
            pwd = self.pass_entry.get()
            port = self.port_entry.get()
            if not all([host, user, pwd]):
                self._log_styled("Missing SSH credentials!", "error")
                return
            self.tunnel = injector.SSHTunnel(host, port, user, pwd, payload, lport)
        elif proto == "SSL/TLS":
            self.tunnel = injector.SSLTunnel(self.sni_entry.get(), self.ssl_port_entry.get(), payload, lport)
        elif proto == "Shadowsocks":
            self.tunnel = injector.ShadowsocksTunnel(payload, lport)
        elif proto == "V2Ray":
            self.tunnel = injector.V2RayTunnel(payload, lport)
        else:
            self._log_styled(f"Protocol {proto} is experimental.", "warn")
            return

        self.tunnel.logger = self.log
        self._set_connected(True)
        threading.Thread(target=self.tunnel.start, daemon=True).start()

    def stop_tunnel(self):
        if self.tunnel:
            self.tunnel.stop()
        self._set_connected(False)
        self._log_styled("Tunnel terminated.", "warn")

    def import_config(self):
        f = filedialog.askopenfilename(filetypes=[("EHI Config", "*.ehi"), ("All Files", "*.*")])
        if not f:
            return
        self._log_styled(f"Loading config: {f}", "info")
        cfg = injector.parse_ehi(f)
        if "error" in cfg:
            if messagebox.askyesno("⟐ EHI LOCKED ⟐",
                                    "This .ehi file is encrypted.\n\nApply standard Hutch Zero settings?"):
                self.proto_var.set("SSH")
                self.on_protocol_change()
                self.payload_entry.delete("1.0", tk.END)
                self.payload_entry.insert("1.0", "GET / HTTP/1.1[crlf]Host: hutch.lk[crlf]Connection: Keep-Alive[crlf][crlf]")
                self._log_styled("Hutch Zero defaults applied.", "ok")
        else:
            self._log_styled("Config imported successfully!", "ok")

    def on_closing(self):
        if self.anim_id:
            self.root.after_cancel(self.anim_id)
        if self.tunnel:
            self.tunnel.stop()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = CyberpunkApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
