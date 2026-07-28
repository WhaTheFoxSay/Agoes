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

### 1. Requirements

- Python 3.8 or higher
- `sudo` privileges (required for raw network socket access during Netinstall)

### 2. Installation

Clone this repository:

```bash
git clone git@github.com:YOUR_USERNAME/Agoes.git
cd Agoes
```

Install engine dependencies:

```bash
python3 -m pip install --break-system-packages -e pynetinstall_repo
```

### 3. Usage

Run the Agoes TUI application with `sudo`:

```bash
sudo python3 netinstall_tui.py
```

---

## 📜 License

Distributed under the GNU General Public License v3.0 (GPLv3).
