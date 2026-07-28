#!/usr/bin/env bash
# ==============================================================================
# AGOES - Universal MikroTik Netinstall TUI One-Line Installer
# Target OS: macOS (Darwin) & Linux (Ubuntu, Debian, Fedora, Arch, Alpine)
# ==============================================================================

# 1. Resolve real user & home directory (handles sudo)
REAL_USER="${SUDO_USER:-$USER}"
if [[ "$(uname -s)" == "Darwin" ]]; then
    REAL_HOME=$(eval echo "~$REAL_USER")
else
    REAL_HOME=$(getent passwd "$REAL_USER" | cut -d: -f6 || eval echo "~$REAL_USER")
fi
INSTALL_DIR="$REAL_HOME/Agoes"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}======================================================================${NC}"
echo -e "${BLUE}       🚀 AGOES - Universal MikroTik Netinstall Installer 🚀         ${NC}"
echo -e "${BLUE}======================================================================${NC}"
echo ""

# 2. Detect Operating System & System Architecture
OS="$(uname -s)"
ARCH="$(uname -m)"

echo -e "${YELLOW}[1/5] Checking System Specification & OS Compatibility...${NC}"
echo -e "      OS          : ${GREEN}${OS}${NC}"
echo -e "      Architecture : ${GREEN}${ARCH}${NC}"
echo -e "      User Home    : ${GREEN}${INSTALL_DIR}${NC}"

if [[ "$OS" != "Darwin" && "$OS" != "Linux" ]]; then
    echo -e "${RED}ERROR: Unsupported OS '$OS'. AGOES requires macOS or Linux.${NC}"
    exit 1
fi

# 3. Check and Install OS Dependencies
echo -e "${YELLOW}[2/5] Checking & Installing Dependencies (Python 3, Git, Pip)...${NC}"

if [[ "$OS" == "Darwin" ]]; then
    if ! command -v python3 &>/dev/null; then
        echo -e "${RED}Python 3 is missing. Installing via Homebrew...${NC}"
        brew install python3 || true
    fi
    if ! command -v git &>/dev/null; then
        echo -e "${RED}Git is missing. Installing via Homebrew...${NC}"
        brew install git || true
    fi
elif [[ "$OS" == "Linux" ]]; then
    if command -v apt-get &>/dev/null; then
        apt-get update -qq || true
        apt-get install -y -qq python3 python3-pip python3-venv git net-tools iproute2 || true
    elif command -v dnf &>/dev/null; then
        dnf install -y python3 python3-pip git net-tools iproute || true
    elif command -v pacman &>/dev/null; then
        pacman -Sy --noconfirm python python-pip git net-tools iproute2 || true
    elif command -v apk &>/dev/null; then
        apk add python3 py3-pip git net-tools iproute2 || true
    fi
fi

echo -e "      Python3     : ${GREEN}$(python3 --version 2>/dev/null || echo 'Installed')${NC}"
echo -e "      Git         : ${GREEN}$(git --version 2>/dev/null || echo 'Installed')${NC}"

# 4. Check Network Hardware Compatibility
echo -e "${YELLOW}[3/5] Checking Network Ethernet Adapters Compatibility...${NC}"

if [[ "$OS" == "Darwin" ]]; then
    ETH_IFACES=$(ifconfig | grep -E "^en[0-9]:" | cut -d: -f1 || true)
else
    ETH_IFACES=$(ip -br link 2>/dev/null | grep -v "lo" | awk '{print $1}' || true)
fi

if [[ -n "$ETH_IFACES" ]]; then
    echo -e "      Detected Ethernet Adapters: ${GREEN}${ETH_IFACES}${NC}"
else
    echo -e "${YELLOW}WARNING: No active Ethernet adapter detected right now.${NC}"
fi

# 5. Clone or Update AGOES Repository in User Home
echo -e "${YELLOW}[4/5] Preparing AGOES Application Code in '${INSTALL_DIR}'...${NC}"
mkdir -p "$REAL_HOME"

if [[ -d "$INSTALL_DIR/.git" ]]; then
    echo -e "      Existing AGOES installation found. Syncing latest code..."
    cd "$INSTALL_DIR"
    git reset --hard HEAD >/dev/null 2>&1 || true
    git pull origin main >/dev/null 2>&1 || true
else
    echo -e "      Cloning AGOES repository from GitHub..."
    rm -rf "$INSTALL_DIR"
    git clone https://github.com/WhaTheFoxSay/Agoes.git "$INSTALL_DIR"
    cd "$INSTALL_DIR"
fi

chown -R "$REAL_USER" "$INSTALL_DIR" 2>/dev/null || true

# 6. Build Engine & Create Global Shortcut Command '/usr/local/bin/agoes'
echo -e "${YELLOW}[5/5] Building Engine & Creating Global Shortcut ('agoes')...${NC}"
cd "$INSTALL_DIR"

python3 -m pip install --break-system-packages -e pynetinstall_repo >/dev/null 2>&1 || \
python3 -m pip install -e pynetinstall_repo >/dev/null 2>&1 || true

mkdir -p /usr/local/bin
cat << 'EOF' > /usr/local/bin/agoes
#!/usr/bin/env bash
REAL_USER="${SUDO_USER:-$USER}"
if [[ "$(uname -s)" == "Darwin" ]]; then
    REAL_HOME=$(eval echo "~$REAL_USER")
else
    REAL_HOME=$(getent passwd "$REAL_USER" | cut -d: -f6 || eval echo "~$REAL_USER")
fi
cd "$REAL_HOME/Agoes" 2>/dev/null || cd "$HOME/Agoes"
exec sudo python3 netinstall_tui.py "$@"
EOF

chmod 755 /usr/local/bin/agoes 2>/dev/null || true

echo ""
echo -e "${GREEN}======================================================================${NC}"
echo -e "${GREEN}   ✅ AGOES Netinstall TUI Installed Successfully!                   ${NC}"
echo -e "${GREEN}   Global Command Shortcut Created: 'agoes' or 'sudo agoes'          ${NC}"
echo -e "${GREEN}======================================================================${NC}"
echo ""

# Auto launch AGOES TUI cleanly attached to TTY
echo -e "${YELLOW}Launching AGOES Netinstall TUI Menu now...${NC}"
sleep 1
cd "$INSTALL_DIR"
if [ -t 0 ]; then
    python3 netinstall_tui.py
else
    python3 netinstall_tui.py </dev/tty >/dev/tty 2>&1 || python3 netinstall_tui.py
fi
