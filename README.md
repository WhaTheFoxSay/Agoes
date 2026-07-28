# MikroTik Netinstall TUI (Terminal User Interface)

A cross-platform (macOS & Linux) Terminal User Interface (TUI) tool inspired by **Minicom / Ncurses**, designed to flash and restore MikroTik RouterOS devices natively without Windows, Wine, or complex GUI dependencies.

![License](https://img.shields.io/badge/license-GPL3-blue.svg)
![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Linux-lightgrey.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-brightgreen.svg)

---

## 🌟 Key Features

- 🖥️ **Minicom-Style Boxed TUI**: Compact, responsive, terminal-native UI with keyboard navigation (`Up/Down`, `Left/Right`, `Tab`, `Enter`).
- 🌐 **Cross-Platform**: Runs natively on both **macOS (Darwin)** and **Linux**.
- 🔌 **Auto Interface Detection**: Automatically discovers physical Ethernet network adapters and MAC addresses.
- 📥 **Online RouterOS NPK Downloader**: Choose from RouterOS **v6** (Stable/Long-term) or **v7** (Modern) branches and auto-download official `.npk` packages directly from MikroTik CDN.
- 🛠️ **Embedded Bootloader Extractor**: Includes tools to extract native boot ELF images directly from official MikroTik executables.
- 💬 **Interactive Modal Dialogs**: Minicom-style pop-up windows with `[ OK ]`, `[ CANCEL ]`, and `[ BACK ]` buttons.

---

## 🚀 Quick Start

### 1. Requirements

- Python 3.8 or higher
- `sudo` privileges (required for raw network socket access during Netinstall)

### 2. Installation

Clone this repository:

```bash
git clone https://github.com/YOUR_USERNAME/mikrotik-netinstall-tui.git
cd mikrotik-netinstall-tui
```

Install engine dependencies:

```bash
python3 -m pip install --break-system-packages -e pynetinstall_repo
```

### 3. Usage

Run the TUI application with `sudo`:

```bash
sudo python3 netinstall_tui.py
```

---

## 📋 How to Flash MikroTik RouterOS

1. **Select Network Interface**: Choose your connected Ethernet adapter (e.g., `en0` on macOS or `eth0` on Linux).
2. **Select Target Architecture**: Choose target CPU architecture (e.g., `ARM` for RB450Gx4, `ARM64`, `MIPSBE`, `MMIPS`, etc.).
3. **Select RouterOS Version**: Choose RouterOS **v6** or **v7** branch and specific release (e.g., `6.49.13` or `7.12.1`).
4. **Download NPK**: Press `[Enter]` on `Download NPK from MikroTik CDN` to automatically fetch the `.npk` package.
5. **Start Server**: Press `[Enter]` on `[ START NETINSTALL SERVER ]`.
6. **Trigger Router Reset**:
   - Power off your MikroTik router.
   - Press and **hold the RESET button**.
   - Power on the router while holding RESET for ~15 seconds until the LED turns off.
   - The TUI will detect the router, format the NAND, and flash the RouterOS package automatically!

---

## 📜 License

Distributed under the GNU General Public License v3.0 (GPLv3).
