# AGOES - Universal MikroTik Netinstall TUI

**AGOES** is a cross-platform (macOS & Linux) Terminal User Interface (TUI) tool inspired by **Minicom / Ncurses**, designed to flash and restore MikroTik RouterOS devices natively without Windows, Wine, or complex GUI dependencies.

![License](https://img.shields.io/badge/license-GPL3-blue.svg)
![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Linux-lightgrey.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-brightgreen.svg)

---

## 🌟 Features of Agoes

- 🖥️ **Minicom-Style Boxed TUI**: Compact, responsive, terminal-native UI with keyboard navigation (`Up/Down`, `Left/Right`, `Tab`, `Enter`).
- 🌐 **Cross-Platform**: Runs natively on both **macOS (Darwin)** and **Linux**.
- 🔌 **Auto Interface Detection**: Automatically discovers physical Ethernet network adapters and MAC addresses.
- 📥 **Online RouterOS NPK Downloader**: Choose from RouterOS **v6** (Stable/Long-term) or **v7** (Modern) branches and auto-download official `.npk` packages directly from MikroTik CDN.
- 🛠️ **Embedded Bootloader Extractor**: Includes tools to extract native boot ELF images directly from official MikroTik executables.
- 💬 **Interactive Modal Dialogs**: Minicom-style pop-up windows with `[ OK ]`, `[ CANCEL ]`, and `[ BACK ]` buttons.

---

## 🚀 Quick Start

### ⚡ One-Line Automatic Installer (Recommended)

Just run this single command in your macOS or Linux terminal:

```bash
curl -sSL https://raw.githubusercontent.com/WhaTheFoxSay/Agoes/main/install.sh | sudo bash
```

The installer will automatically:
1. Detect OS (macOS or Linux distro) & System Architecture.
2. Check and auto-install Python 3, Git, and Pip dependencies.
3. Scan for compatible Ethernet adapters.
4. Clone/Update the repository and build the `pynetinstall` engine.
5. Create the global `sudo agoes` system shortcut command.
6. **Automatically launch the AGOES Netinstall TUI Menu immediately!**

---

### 🖥️ How to Open & Run AGOES

After running the 1-liner installer, you can open AGOES anytime using either:

#### Option A: Shortcut Command (Recommended)
Just open any terminal window and type:

```bash
sudo agoes
```

#### Option B: Direct Python Command
```bash
cd ~/Agoes && sudo python3 netinstall_tui.py
```

---

## 📜 License

Distributed under the GNU General Public License v3.0 (GPLv3).
