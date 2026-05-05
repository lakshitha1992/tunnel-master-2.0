<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-00f0ff?style=for-the-badge&logo=python&logoColor=00f0ff&labelColor=0a0a0f" />
  <img src="https://img.shields.io/badge/License-MIT-ff0090?style=for-the-badge&labelColor=0a0a0f" />
  <img src="https://img.shields.io/badge/Platform-Windows%20|%20Linux-b000ff?style=for-the-badge&labelColor=0a0a0f" />
  <img src="https://img.shields.io/badge/UI-Cyberpunk%20Theme-39ff14?style=for-the-badge&labelColor=0a0a0f" />
</p>

<h1 align="center">⚡ TUNNEL//MASTER v2.0 ⚡</h1>
<h3 align="center">Multi-Protocol Python Tunnel Client — Cyberpunk Edition</h3>

<p align="center">
  A sleek, cyberpunk-themed desktop application for managing network tunnels across multiple protocols.<br/>
  Built with Python & Tkinter. Designed for developers, network engineers, and power users.
</p>

---

## 🌃 Overview

**Tunnel Master 2.0** is a multi-protocol tunneling client with a stunning cyberpunk-inspired interface. It provides a unified dashboard to configure, connect, and monitor network tunnels using various protocols — all from one app.

> ⚠️ **Disclaimer:** This tool is intended for **educational and authorized use only**. Do not use it to bypass network restrictions or violate any terms of service. The developers are not responsible for any misuse.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 **Multi-Protocol** | SSH, SSL/TLS, Shadowsocks, V2Ray, DNS Tunnel |
| 🎨 **Cyberpunk UI** | Neon glow borders, scanline animation, dark theme |
| 📂 **EHI Import** | Load `.ehi` configuration files with auto-detection |
| 📝 **Payload Editor** | Custom HTTP payload injection with placeholder support |
| 📊 **Live Logs** | Color-coded, real-time system log with icons |
| 🔄 **Dynamic Settings** | UI adapts automatically based on selected protocol |
| 🟢 **Status Indicator** | Live connection status with visual feedback |

---

## 🖥️ Supported Protocols

| Protocol | Status | Color |
|---|---|---|
| SSH | ✅ Fully Implemented | 🟦 Cyan |
| SSL/TLS (Stunnel) | ✅ Fully Implemented | 🟩 Green |
| Shadowsocks | 🔧 Structure Ready | 🟪 Purple |
| V2Ray (VMess) | 🔧 Structure Ready | 🩷 Pink |
| DNS Tunnel | 🔧 Structure Ready | 🟨 Yellow |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Installation

```bash
# Clone the repository
git clone https://github.com/lakshitha1992/tunnel-master-2.0.git
cd tunnel-master-2.0

# Install dependencies
pip install -r requirements.txt

# Launch the app
python main.py
```

### Dependencies

| Package | Purpose |
|---|---|
| `paramiko` | SSH tunnel connections |

> Tkinter and SSL are included with Python's standard library.

---

## 📂 Project Structure

```
tunnel-master-2.0/
├── main.py            # Cyberpunk GUI application
├── injector.py        # Multi-protocol tunnel engine
├── requirements.txt   # Python dependencies
├── .gitignore         # Git ignore rules
└── README.md          # This file
```

---

## 🎮 Usage

1. **Select Protocol** — Use the dropdown to choose your tunnel method (SSH, SSL/TLS, etc.)
2. **Enter Settings** — The settings panel adapts to the selected protocol
3. **Configure Payload** — Edit the HTTP payload or use the default Hutch Zero preset
4. **Connect** — Click the `CONNECT` button and monitor the live logs
5. **Import Config** — Use the `IMPORT CONFIG` button to load `.ehi` files

### Payload Placeholders

| Placeholder | Replaced With |
|---|---|
| `[host]` | Target hostname |
| `[crlf]` | Carriage Return + Line Feed |
| `[lf]` | Line Feed |
| `[cr]` | Carriage Return |
| `[protocol]` | `HTTP/1.1` |
| `[ua]` | User-Agent string |

---

## 🎨 UI Preview

The interface features:
- **Neon glow borders** that change color per protocol
- **CRT scanline animation** for authentic cyberpunk feel
- **Color-coded logs** — Info (cyan), Warnings (yellow), Errors (pink), Success (green)
- **Protocol badges** displayed as colored chips
- **Deep dark theme** (`#0a0a0f`) with card-style panels

---

## 🛠️ Tech Stack

- **Language:** Python 3
- **GUI Framework:** Tkinter (built-in)
- **SSH Library:** Paramiko
- **SSL/TLS:** Python `ssl` module (built-in)
- **Architecture:** Modular class-based tunnel engine

---

## 📜 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🤝 Contributing

Contributions are welcome! Feel free to:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 👤 Author

**Lakshitha** — [@lakshitha1992](https://github.com/lakshitha1992)

---

<p align="center">
  <b>─── TUNNEL//MASTER © 2026 ── Cyberpunk Edition ───</b><br/>
  <sub>Built with ⚡ by developers, for developers.</sub>
</p>
