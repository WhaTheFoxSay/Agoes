# BACAPROJECT - Dokumentasi & Petunjuk Konteks AI (Project AGOES)

Dokumen ini dibuat khusus agar AI / Agentic AI pada sesi percakapan baru dapat langsung memahami **struktur project, arsitektur sistem, aturan jaringan, serta tata cara deploy, pull, dan push** dari repository **AGOES**.

---

## 📌 1. Ringkasan & Branding Project

- **Nama Project**: **AGOES** (Universal MikroTik Netinstall TUI)
- **Repository GitHub**: `git@github.com:WhaTheFoxSay/Agoes.git`
- **Tujuan Utama**: Aplikasi Terminal User Interface (TUI) lintas platform (macOS & Linux) bergaya **Minicom / Ncurses Boxed Dialog** untuk melakukan instalasi / pemulihan (*flashing/netinstall*) perangkat RouterBoard MikroTik secara native tanpa perlu Windows, Wine, atau GUI kompleks.
- **Versi Rilis**: v3.0 Minicom Boxed Dialog Edition.

---

## 📁 2. Struktur Direktori Project

```text
openwrt-450gx4 / AGOES
├── bacaproject.md               # [DOKUMEN INI] Panduan Konteks AI & Petunjuk Deploy/Git
├── README.md                    # Dokumentasi utama project untuk pengguna publik
├── install.sh                   # Universal 1-Line Auto Installer Script (macOS & Linux)
├── netinstall_tui.py            # Main App: TUI Minicom Boxed Interface (Python Curses)
├── extract_bootimages.py        # Utility: Ekstraktor Kernel Bootloader ELF dari netinstall64.exe
├── pynetinstall.ini             # File Konfigurasi default NPK & Flashing
├── .gitignore                   # Konfigurasi pengabaian file biner besar & cache
└── pynetinstall_repo/           # Core Engine: Modul Protokol Netinstall (Python)
    ├── pynetinstall/
    │   ├── flash.py             # Logic Flasher, Verifikasi NPK (Patch: support routeros-arm)
    │   ├── network.py           # Logic Socket UDP (Patch: Broadcast en0 192.168.1.255 & Unicast)
    │   ├── interface.py         # Data struktur informasi router (MAC, Arch, Model)
    │   └── plugins/             # Plugin penanganan NPK & RSC
    └── setup.py                 # Setup installer modul pynetinstall
```

---

## 🛠️ 3. Prasyarat & Penanganan Jaringan (PENTING UNTUK AI)

### A. Prioritas Layanan Jaringan (macOS Network Service Order)
Di macOS, kartu LAN Ethernet (`en0`) secara bawaan berada di atas Wi-Fi (`en1`). Saat kabel LAN MikroTik dicolok, macOS sering mencabut gateway internet dari Wi-Fi.  
**Aturan Utama**: Wi-Fi (`en1`) HARUS diset sebagai Service #1 agar internet (browsing/AI chat) tetap aktif 100% bersamaan dengan Ethernet LAN (`en0` - MikroTik).

- Perintah Atur Prioritas:
  ```bash
  networksetup -ordernetworkservices "Wi-Fi" "Ethernet" "Tailscale" "Kantor" "L2TP INAN" "Kantor (L2TP)" "Urban VPN Desktop"
  ```

### B. Patch Khusus Pada Engine (`pynetinstall_repo`)
1. **Patch NPK Verification (`flash.py`)**: Paket resmi RouterOS v6 untuk ARM bernama `routeros-arm` (bukan `system`). Verifikasi NPK sudah di-patch agar menerima header `routeros-*`.
2. **Patch Subnet Broadcast UDP (`network.py`)**: Paket penawaran (`OFFR`) dikirim langsung ke `255.255.255.255`, `192.168.1.255` (Subnet `en0`), dan `192.168.1.50` (Direct IP) agar tidak terlempar ke Wi-Fi.

---

## 🚀 4. Cara Menjalankan & Deploy Aplikasi (Commands for AI)

### A. Menginstal Modul Engine (Sekali di Awal)
```bash
python3 -m pip install --break-system-packages -e pynetinstall_repo
```

### B. Menjalankan Aplikasi TUI (Deploy Main App)
Aplikasi harus dijalankan dengan `sudo` karena memerlukan akses raw socket UDP pada port 5000 / 2000:

```bash
sudo python3 netinstall_tui.py
```

### C. Alur Penggunaan Aplikasi TUI:
1. **Pilih Network Interface**: Pilih Ethernet LAN (misal `en0` di macOS atau `eth0` di Linux).
2. **Pilih Target Arsitektur**: Pilih CPU Router (misal `ARM` untuk RB450Gx4, `ARM64`, `MIPSBE`, dll).
3. **Pilih Versi RouterOS**: Pilih Branch `RouterOS v6` atau `RouterOS v7`, lalu pilih versi rilis.
4. **Download NPK Online**: Tekan `[Enter]` pada `Download NPK from MikroTik CDN` untuk mengunduh paket resmi otomatis.
5. **Start Server**: Tekan `[Enter]` pada `[ START NETINSTALL SERVER ]`.
6. **Trigger Router**: Cabut power router MikroTik -> Tahan tombol **RESET** -> Colok power kembali (~15 detik hingga LED mati).

---

## 🔄 5. Cara Pull & Push Git (Repository AGOES)

Project ini menggunakan SSH Deploy Key khusus yang disimpan di `~/.ssh/id_ed25519_agoes` dan terkonfigurasi otomatis pada `~/.ssh/config`.

### A. Cara Pull Update Terbaru dari GitHub:
```bash
git pull origin main
```

### B. Cara Push Perubahan Kode Baru ke GitHub:
Jika ada perubahan kode atau fitur baru, jalankan:
```bash
git add .
git commit -m "Deskripsi perubahan kode"
git push origin main
```

---

## 💡 6. Petunjuk Khusus Untuk AI Assistant Sesi Mendatang

Jika pengguna meminta Anda (AI) untuk melakukan perubahan atau perbaikan pada project ini di sesi percakapan baru:
1. **BACA DOKUMEN INI (`bacaproject.md`) PERTAMA KALI** untuk memahami arsitektur dan riwayat project.
2. **ATURAN WAJIB UPDATE TRACK RECORD**: Setiap kali Anda melakukan perubahan kode, perbaikan bug, atau penambahan fitur, Anda **WAJIB menambahkan catatan perubahannya pada Seksi 7 (Catatan Perubahan & Pemeliharaan)** di dokumen ini agar riwayat pemeliharaan (*track record*) selalu tercatat rapi.
3. Pastikan setiap pengujian UI Curses di `netinstall_tui.py` menggunakan fungsi aman `safe_addstr` untuk mencegah error boundary `_curses.error: addwstr() returned ERR`.
4. Selalu pertahankan fitur pencarian otomatis interface, penanganan modal pop-up dengan tombol `[ OK ]`, `[ CANCEL ]`, `[ BACK ]`, dan pengunduhan NPK otomatis dari CDN MikroTik.

---

## 📑 7. Catatan Perubahan & Pemeliharaan (Maintenance Track Record)

| Tanggal | Versi | Pengubah | Ringkasan Perubahan / Maintenance |
| :--- | :--- | :--- | :--- |
| **2026-07-27** | `v1.0` | Antigravity AI & User | Inisialisasi awal ekstrasi kernel bootloader MikroTik `netinstall-6.49.13-id137-ARM.elf` & penyiapan `dnsmasq` + `pynetinstall`. |
| **2026-07-27** | `v2.0` | Antigravity AI & User | Patch NPK Verification (`routeros-arm`), patch UDP Subnet Broadcast routing (`192.168.1.255`), penambahan pengunduh otomatis NPK dari CDN MikroTik. |
| **2026-07-27** | `v3.0` | Antigravity AI & User | Perombakan UI TUI ala Minicom Boxed Dialog dengan Pop-up Modal, Submenu v6/v7, tombol `[ OK ] [ CANCEL ] [ BACK ]`, dan penanganan error `safe_addstr`. |
| **2026-07-28** | `v3.1` | Antigravity AI & User | Perilisan resmi branding **`AGOES`**, penyiapan SSH Deploy Key (`id_ed25519_agoes`), penyesuaian `IdentitiesOnly yes`, pembuatan `bacaproject.md`, dan sinkronisasi awal ke repo `WhaTheFoxSay/Agoes`. |
| **2026-07-28** | `v3.2` | Antigravity AI & User | Penambahan One-Line Auto Installer script `install.sh` untuk deteksi otomatis spek OS, dependency, ethernet adapter, dan auto-launch TUI. |

> *Catatan untuk AI / Pengembang: Selalu tambahkan baris baru pada tabel di atas setiap kali Anda melakukan pemeliharaan atau update pada repository ini.*

