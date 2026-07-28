#!/usr/bin/env python3
"""
MikroTik Netinstall Professional Minicom-Style Boxed TUI v3.3
Features: Compact Boxed Windows, Pop-up Dialog Modals, v6/v7 Submenus, OK/CANCEL/BACK Buttons, Built-in Uninstaller.
"""

import sys
import os
import subprocess
import glob
import time
import curses
import threading
import urllib.request
import platform

# Available RouterOS Architectures
ARCHITECTURES = [
    ("ARM", "ARM 32-bit (RB450Gx4, cAP ac, hAP ac2, etc.)"),
    ("ARM64", "ARM 64-bit (RB5009, CCR2004, hAP ax3, etc.)"),
    ("MIPSBE", "MIPS Big Endian (RB951, RB750, hAP ac, etc.)"),
    ("MMIPS", "MediaTek MIPS (hEX r3, hEX S, etc.)"),
    ("TILE", "Tilera 36/72 core (CCR1009, CCR1016, CCR1036)"),
    ("PPC", "PowerPC (RB1100AHx2, RB800)"),
    ("x86", "x86 PC / CHR")
]

# RouterOS Branch & Version Maps
RO_VERSIONS = {
    "RouterOS v6 (Stable & Long-Term)": [
        "6.49.13", "6.49.12", "6.49.10", "6.49.7", "6.48.6", "6.47.10"
    ],
    "RouterOS v7 (Modern & Development)": [
        "7.15.3", "7.14.3", "7.12.1", "7.11.2", "7.10.2", "7.8"
    ]
}

def get_net_interfaces():
    """Detect available network interfaces on macOS / Linux"""
    interfaces = []
    if os.path.exists("/sys/class/net"):
        for name in os.listdir("/sys/class/net"):
            if name in ["lo"] or name.startswith(("docker", "veth", "br-")):
                continue
            mac = "N/A"
            ip = "N/A"
            try:
                with open(f"/sys/class/net/{name}/address") as f:
                    mac = f.read().strip()
            except Exception:
                pass
            interfaces.append({"name": name, "mac": mac, "ip": ip})
        if interfaces:
            return interfaces

    try:
        out = subprocess.check_output(["ifconfig"], text=True)
        current_if = None
        mac = None
        ip = None
        for line in out.splitlines():
            if line and not line.startswith(("\t", " ")):
                if current_if:
                    interfaces.append({"name": current_if, "mac": mac or "N/A", "ip": ip or "N/A"})
                current_if = line.split(":")[0]
                mac = None
                ip = None
            if "ether" in line or "HWaddr" in line:
                mac = line.split("ether" if "ether" in line else "HWaddr")[-1].strip().split()[0]
            if "inet " in line:
                ip = line.split("inet")[1].strip().split()[0]
        if current_if:
            interfaces.append({"name": current_if, "mac": mac or "N/A", "ip": ip or "N/A"})
    except Exception:
        pass
        
    return [i for i in interfaces if not i["name"].startswith(("lo", "gif", "stf", "llw", "awdl", "bridge", "utun", "ap", "anpi"))]

def find_files(extension):
    cwd = os.getcwd()
    downloads = os.path.expanduser("~/Downloads/openwrt-450gx4")
    files = glob.glob(os.path.join(cwd, f"*{extension}")) + glob.glob(os.path.join(downloads, f"*{extension}"))
    return sorted(list(set(files)))

class NetinstallTUI:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.interfaces = get_net_interfaces()
        self.npk_files = find_files(".npk")
        self.elf_files = find_files(".elf")
        
        self.selected_if = 0
        self.selected_arch = "arm"
        self.selected_branch = "RouterOS v6 (Stable & Long-Term)"
        self.selected_ver = "6.49.13"
        self.selected_npk = 0
        self.selected_elf = 0
        self.selected_main_menu = 0
        
        self.downloading = False
        self.download_progress = 0
        self.status_msg = "Ready. Select options or press [Enter] to configure."
        self.logs = [f"System OS: {platform.system()} ({platform.machine()})"]
        self.running = False

        curses.start_color()
        curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLUE)   # Header / Footer / Minicom Title
        curses.init_pair(2, curses.COLOR_BLACK, curses.COLOR_CYAN)   # Selected Item Highlight
        curses.init_pair(3, curses.COLOR_GREEN, -1)                  # Success
        curses.init_pair(4, curses.COLOR_RED, -1)                    # Error / Uninstall
        curses.init_pair(5, curses.COLOR_YELLOW, -1)                 # Active Status
        curses.init_pair(6, curses.COLOR_CYAN, -1)                   # Box Border

    def safe_addstr(self, y, x, text, attr=curses.A_NORMAL):
        try:
            height, width = self.stdscr.getmaxyx()
            if y < height and x < width:
                self.stdscr.addstr(y, x, text[:width - x - 1], attr)
        except curses.error:
            pass

    def draw_box(self, y, x, height, width, title=""):
        """Draw ASCII box with title"""
        try:
            self.stdscr.attron(curses.color_pair(6))
            self.safe_addstr(y, x, "+" + "-" * (width - 2) + "+")
            for i in range(1, height - 1):
                self.safe_addstr(y + i, x, "|")
                self.safe_addstr(y + i, x + width - 1, "|")
            self.safe_addstr(y + height - 1, x, "+" + "-" * (width - 2) + "+")
            self.stdscr.attroff(curses.color_pair(6))
            
            if title:
                t_str = f" [ {title} ] "
                self.safe_addstr(y, x + (width - len(t_str)) // 2, t_str, curses.A_BOLD)
        except curses.error:
            pass

    def popup_select(self, title, items, current_idx=0):
        """Minicom-style Modal Popup Dialog with OK, CANCEL, and BACK buttons"""
        height, width = self.stdscr.getmaxyx()
        box_h = min(len(items) + 6, height - 4)
        box_w = min(74, width - 4)
        start_y = (height - box_h) // 2
        start_x = (width - box_w) // 2

        idx = current_idx
        focus_button = 0 # 0=List, 1=OK, 2=CANCEL, 3=BACK

        while True:
            # 1. Clear background of popup window area to prevent main window bleed-through
            for r in range(box_h):
                self.safe_addstr(start_y + r, start_x, " " * box_w)

            # 2. Draw Box Overlay
            self.draw_box(start_y, start_x, box_h, box_w, title)
            
            # 3. Draw List
            list_max = box_h - 4
            for i in range(min(len(items), list_max)):
                item_str = str(items[i])
                attr = curses.color_pair(2) if (i == idx and focus_button == 0) else curses.A_NORMAL
                self.safe_addstr(start_y + 2 + i, start_x + 3, f"{'>' if i == idx else ' '} {item_str[:box_w-8]}", attr)

            # 4. Draw Buttons [ OK ] [ CANCEL ] [ BACK ]
            btn_y = start_y + box_h - 2
            ok_attr = curses.A_REVERSE if focus_button == 1 else curses.A_BOLD
            cancel_attr = curses.A_REVERSE if focus_button == 2 else curses.A_BOLD
            back_attr = curses.A_REVERSE if focus_button == 3 else curses.A_BOLD
            
            btn_str = " [ OK ]   [ CANCEL ]   [ BACK ] "
            self.safe_addstr(btn_y, start_x + (box_w - len(btn_str))//2, btn_str)
            if focus_button == 1:
                self.safe_addstr(btn_y, start_x + (box_w - len(btn_str))//2 + 1, "[ OK ]", ok_attr)
            elif focus_button == 2:
                self.safe_addstr(btn_y, start_x + (box_w - len(btn_str))//2 + 10, "[ CANCEL ]", cancel_attr)
            elif focus_button == 3:
                self.safe_addstr(btn_y, start_x + (box_w - len(btn_str))//2 + 23, "[ BACK ]", back_attr)

            self.stdscr.refresh()
            key = self.stdscr.getch()

            if key == curses.KEY_UP:
                if focus_button == 0:
                    idx = (idx - 1) % len(items)
                else:
                    focus_button = 0
            elif key == curses.KEY_DOWN:
                if focus_button == 0:
                    idx = (idx + 1) % len(items)
                else:
                    focus_button = 0
            elif key == curses.KEY_RIGHT or key == 9: # Tab
                focus_button = (focus_button + 1) % 4
            elif key == curses.KEY_LEFT:
                focus_button = (focus_button - 1) % 4
            elif key in [curses.KEY_ENTER, 10, 13]:
                if focus_button in [0, 1]:
                    return ("OK", idx)
                elif focus_button == 2:
                    return ("CANCEL", current_idx)
                elif focus_button == 3:
                    return ("BACK", current_idx)
            elif key in [27, ord('q'), ord('Q')]: # ESC
                return ("CANCEL", current_idx)

    def draw_main_window(self):
        self.stdscr.clear()
        height, width = self.stdscr.getmaxyx()
        
        # 1. Header (Minicom Title)
        header = f" AGOES - MikroTik Netinstall Minicom Edition [{platform.system()}] v3.3 ".center(width, " ")
        try:
            self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
            self.safe_addstr(0, 0, header)
            self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        except curses.error:
            pass

        # 2. Main Outer Box
        self.draw_box(1, 1, height - 2, width - 2, " MAIN MENU & CONFIGURATION ")

        # Menu Options
        row = 3
        if_info = self.interfaces[self.selected_if] if self.interfaces else {"name": "None", "mac": "N/A", "ip": "N/A"}
        options = [
            f"1. Select Network Interface   : [{if_info['name']} | MAC: {if_info['mac']}]",
            f"2. Select Target Architecture  : [ {self.selected_arch.upper()} ]",
            f"3. Select RouterOS Version     : [ {self.selected_branch.split()[0]} -> v{self.selected_ver} ]",
            f"4. Download NPK from MikroTik  : [ Auto-Download v{self.selected_ver} ({self.selected_arch}) ]",
            f"5. Choose Local NPK Package    : [{os.path.basename(self.npk_files[self.selected_npk]) if self.npk_files else 'No .npk found'}]",
            "[ START NETINSTALL SERVER ]" if not self.running else "[ STOP NETINSTALL SERVER ]",
            "[ UNINSTALL AGOES APPLICATION ]"
        ]

        for i, opt in enumerate(options):
            attr = curses.color_pair(2) if i == self.selected_main_menu else curses.A_NORMAL
            if i == 5:
                attr = curses.color_pair(3) | curses.A_BOLD if not self.running else curses.color_pair(4) | curses.A_BOLD
                if self.selected_main_menu == 5:
                    attr |= curses.A_REVERSE
            elif i == 6:
                attr = curses.color_pair(4) | curses.A_BOLD
                if self.selected_main_menu == 6:
                    attr |= curses.A_REVERSE
            self.safe_addstr(row, 4, opt, attr)
            row += 2

        # 3. Inner Box for Live Logs
        log_box_h = height - row - 4
        if log_box_h > 4:
            self.draw_box(row, 3, log_box_h, width - 6, " LIVE SERVER LOGS ")
            display_logs = self.logs[-(log_box_h - 2):]
            for idx, l in enumerate(display_logs):
                self.safe_addstr(row + 1 + idx, 5, l)

        # 4. Footer Bar
        footer_text = f" STATUS: {self.status_msg} | [UP/DOWN]: Move | [ENTER]: Open Menu / Action | [Q]: Quit "
        try:
            self.stdscr.attron(curses.color_pair(1))
            self.safe_addstr(height - 1, 0, footer_text.ljust(width - 1))
            self.stdscr.attroff(curses.color_pair(1))
        except curses.error:
            pass

        self.stdscr.refresh()

    def run(self):
        curses.curs_set(0)
        while True:
            self.draw_main_window()
            key = self.stdscr.getch()

            if key in [ord('q'), ord('Q')]:
                break
            elif key == curses.KEY_UP:
                self.selected_main_menu = (self.selected_main_menu - 1) % 7
            elif key == curses.KEY_DOWN:
                self.selected_main_menu = (self.selected_main_menu + 1) % 7
            elif key in [curses.KEY_ENTER, 10, 13]:
                if self.handle_main_menu_select() == "UNINSTALLED":
                    return

    def handle_main_menu_select(self):
        if self.selected_main_menu == 0:
            # Interface Modal
            items = [f"{i['name']} - MAC: {i['mac']} (IP: {i['ip']})" for i in self.interfaces] if self.interfaces else ["No interface found"]
            res, idx = self.popup_select("SELECT ETHERNET INTERFACE", items, self.selected_if)
            if res == "OK" and self.interfaces:
                self.selected_if = idx
                self.add_log(f"Selected Interface: {self.interfaces[idx]['name']}")

        elif self.selected_main_menu == 1:
            # Architecture Modal
            items = [f"{code} - {desc}" for code, desc in ARCHITECTURES]
            res, idx = self.popup_select("SELECT TARGET ARCHITECTURE", items, 0)
            if res == "OK":
                self.selected_arch = ARCHITECTURES[idx][0].lower()
                self.add_log(f"Selected Architecture: {self.selected_arch.upper()}")

        elif self.selected_main_menu == 2:
            # Step 1: Select Branch (v6 vs v7)
            branches = list(RO_VERSIONS.keys())
            res, b_idx = self.popup_select("SELECT ROUTEROS BRANCH", branches, 0)
            if res == "OK":
                self.selected_branch = branches[b_idx]
                ver_list = RO_VERSIONS[self.selected_branch]
                # Step 2: Select Version in Branch
                res2, v_idx = self.popup_select(f"SELECT VERSION IN {self.selected_branch.split()[0]}", ver_list, 0)
                if res2 == "OK":
                    self.selected_ver = ver_list[v_idx]
                    self.add_log(f"Selected Version: {self.selected_ver} ({self.selected_branch})")

        elif self.selected_main_menu == 3:
            # Download NPK Online
            self.download_npk_online()

        elif self.selected_main_menu == 4:
            # Choose Local NPK Package Modal
            items = [os.path.basename(f) for f in self.npk_files] if self.npk_files else ["No NPK file found"]
            res, idx = self.popup_select("SELECT LOCAL NPK PACKAGE", items, self.selected_npk)
            if res == "OK" and self.npk_files:
                self.selected_npk = idx
                self.add_log(f"Selected local NPK: {os.path.basename(self.npk_files[idx])}")

        elif self.selected_main_menu == 5:
            # Start / Stop Netinstall
            self.toggle_netinstall()

        elif self.selected_main_menu == 6:
            # Uninstall AGOES Application
            res, _ = self.popup_select("CONFIRM UNINSTALLATION", ["Confirm complete removal of AGOES and shortcuts?"], 0)
            if res == "OK":
                self.uninstall_agoes()
                return "UNINSTALLED"

    def uninstall_agoes(self):
        """Cleanly uninstall AGOES application and remove system shortcuts"""
        curses.endwin()
        print("\n==================================================")
        print(" 🗑️  UNINSTALLING AGOES APPLICATION...")
        print("==================================================")
        
        # Remove global executable shortcut
        subprocess.run("sudo rm -f /usr/local/bin/agoes 2>/dev/null", shell=True)
        # Uninstall python engine package
        subprocess.run("python3 -m pip uninstall --break-system-packages -y pynetinstall 2>/dev/null || python3 -m pip uninstall -y pynetinstall 2>/dev/null", shell=True)
        
        print("✅ Shortcut '/usr/local/bin/agoes' removed.")
        print("✅ Engine 'pynetinstall' uninstalled.")
        print("\nAGOES application has been completely uninstalled from your system.")
        print("Thank you for using AGOES Netinstall TUI!\n")
        sys.exit(0)

    def add_log(self, text):
        t = time.strftime("%H:%M:%S")
        self.logs.append(f"[{t}] {text}")

    def download_npk_online(self):
        if self.downloading:
            return
        arch = self.selected_arch
        ver = self.selected_ver
        url = f"https://download.mikrotik.com/routeros/{ver}/routeros-{arch}-{ver}.npk"
        dest_dir = os.path.expanduser("~/Downloads/openwrt-450gx4")
        os.makedirs(dest_dir, exist_ok=True)
        dest_file = os.path.join(dest_dir, f"routeros-{arch}-{ver}.npk")

        def _do_download():
            self.downloading = True
            self.add_log(f"Downloading: routeros-{arch}-{ver}.npk ...")
            try:
                # SSL Fix for macOS Python certificate verification
                import ssl
                ssl_ctx = ssl._create_unverified_context()
                req = urllib.request.urlopen(url, context=ssl_ctx)
                total_size = int(req.getheader("Content-Length", 0))
                downloaded = 0
                block_size = 8192
                with open(dest_file, "wb") as f:
                    while True:
                        buffer = req.read(block_size)
                        if not buffer:
                            break
                        downloaded += len(buffer)
                        f.write(buffer)
                        if total_size > 0:
                            self.download_progress = int(100 * downloaded / total_size)
                self.add_log(f"Download complete: {os.path.basename(dest_file)}")
                self.npk_files = find_files(".npk")
                if dest_file in self.npk_files:
                    self.selected_npk = self.npk_files.index(dest_file)
                self.status_msg = f"Downloaded routeros-{arch}-{ver}.npk successfully!"
            except Exception as e:
                self.add_log(f"Download failed: {e}")
                self.status_msg = f"Download failed: {e}"
            finally:
                self.downloading = False
                self.download_progress = 0

        threading.Thread(target=_do_download, daemon=True).start()

    def toggle_netinstall(self):
        if not self.running:
            if not self.interfaces or not self.npk_files:
                self.status_msg = "ERROR: Missing Interface or NPK file!"
                return
            self.running = True
            self.status_msg = "Netinstall ACTIVE - Power cycle router holding RESET now!"
            self.add_log("Starting Netinstall services...")
            threading.Thread(target=self._start_services, daemon=True).start()
        else:
            self.running = False
            self.status_msg = "Stopped."
            self.add_log("Netinstall services stopped.")

    def _start_services(self):
        if_name = self.interfaces[self.selected_if]['name']
        mac_addr = self.interfaces[self.selected_if]['mac']
        npk_path = self.npk_files[self.selected_npk]
        
        ini_path = "/Users/inan/Downloads/openwrt-450gx4/pynetinstall.ini"
        with open(ini_path, "w") as f:
            f.write(f"[pynetinstall]\nfirmware={npk_path}\n")
            
        self.add_log(f"NPK: {os.path.basename(npk_path)}")
        self.add_log(f"Interface: {if_name} ({mac_addr})")
        self.add_log("Listening for MikroTik. Reset router now!")
        
        cmd = f"sudo python3 -m pynetinstall -i {mac_addr if mac_addr != 'N/A' else if_name} -c {ini_path} -v"
        try:
            proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in proc.stdout:
                if not self.running:
                    proc.terminate()
                    break
                line = line.strip()
                if line:
                    self.add_log(line)
        except Exception as e:
            self.add_log(f"Error: {e}")

def main():
    curses.wrapper(lambda stdscr: NetinstallTUI(stdscr).run())

if __name__ == "__main__":
    main()
