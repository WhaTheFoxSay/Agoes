#!/usr/bin/env bash
# ==============================================================================
# AGOES - Universal MikroTik Netinstall TUI One-Line Installer
# Target OS: macOS (Darwin) & Linux (Ubuntu, Debian, Fedora, Arch, Alpine)
# ==============================================================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}======================================================================${NC}"
echo -e "${BLUE}       🚀 AGOES - Universal MikroTik Netinstall Installer 🚀         ${NC}"
echo -e "${BLUE}======================================================================${NC}"
echo ""

# Ensure script is running with root / sudo permissions
if [[ "$EUID" -ne 0 ]]; then
    echo -e "${YELLOW}Notice: Installing global system shortcuts requires root privileges.${NC}"
    echo -e "Please run the installer command using 'sudo bash':"
    echo -e "  ${GREEN}curl -sSL https://raw.githubusercontent.com/WhaTheFoxSay/Agoes/main/install.sh | sudo bash${NC}"
    echo ""
fi

# 1. Detect Operating System & System Architecture
OS="$(uname -s)"
ARCH="$(uname -m)"

echo -e "${YELLOW}[1/5] Checking System Specification & OS Compatibility...${NC}"
echo -e "      OS          : ${GREEN}${OS}${NC}"
echo -e "      Architecture : ${GREEN}${ARCH}${NC}"

if [[ "$OS" != "Darwin" && "$OS" != "Linux" ]]; then
    echo -e "${RED}ERROR: Unsupported OS '$OS'. AGOES requires macOS or Linux.${NC}"
    exit 1
fi

# 2. Check and Install OS Dependencies
echo -e "${YELLOW}[2/5] Checking & Installing Dependencies (Python 3, Git, Pip)...${NC}"

if [[ "$OS" == "Darwin" ]]; then
    if ! command -v python3 &>/dev/null; then
        echo -e "${RED}Python 3 is missing. Installing via Homebrew...${NC}"
        brew install python3
    fi
    if ! command -v git &>/dev/null; then
        echo -e "${RED}Git is missing. Installing via Homebrew...${NC}"
        brew install git
    fi
elif [[ "$OS" == "Linux" ]]; then
    if command -v apt-get &>/dev/null; then
        apt-get update -qq
        apt-get install -y -qq python3 python3-pip python3-venv git net-tools iproute2
    elif command -v dnf &>/dev/null; then
        dnf install -y python3 python3-pip git net-tools iproute
    elif command -v pacman &>/dev/null; then
        pacman -Sy --noconfirm python python-pip git net-tools iproute2
    elif command -v apk &>/dev/null; then
        apk add python3 py3-pip git net-tools iproute2
    fi
fi

echo -e "      Python3     : ${GREEN}$(python3 --version)${NC}"
echo -e "      Git         : ${GREEN}$(git --version)${NC}"

# 3. Check Network Hardware Compatibility
echo -e "${YELLOW}[3/5] Checking Network Ethernet Adapters Compatibility...${NC}"

if [[ "$OS" == "Darwin" ]]; then
    ETH_IFACES=$(ifconfig | grep -E "^en[0-9]:" | cut -d: -f1 || true)
else
    ETH_IFACES=$(ip -br link | grep -v "lo" | awk '{print $1}' || true)
fi

if [[ -n "$ETH_IFACES" ]]; then
    echo -e "      Detected Ethernet Adapters: ${GREEN}${ETH_IFACES}${NC}"
else
    echo -e "${YELLOW}WARNING: No active Ethernet adapter detected right now.${NC}"
    echo -e "         Connect an Ethernet adapter before flashing.${NC}"
fi

# 4. Clone or Update AGOES Repository
INSTALL_DIR="$HOME/Agoes"
echo -e "${YELLOW}[4/5] Preparing AGOES Application Code in '${INSTALL_DIR}'...${NC}"

if [[ -d "$INSTALL_DIR/.git" ]]; then
    echo -e "      Existing AGOES installation found. Updating via git pull..."
    cd "$INSTALL_DIR"
    git pull origin main || true
else
    echo -e "      Cloning AGOES repository from GitHub..."
    git clone https://github.com/WhaTheFoxSay/Agoes.git "$INSTALL_DIR"
    cd "$INSTALL_DIR"
fi

# 5. Build & Install Engine + System Shortcut
echo -e "${YELLOW}[5/5] Building Engine & Creating Global Shortcut ('sudo agoes')...${NC}"
python3 -m pip install --break-system-packages -e pynetinstall_repo >/dev/null 2>&1 || \
python3 -m pip install -e pynetinstall_repo >/dev/null 2>&1

# Create global shortcut command /usr/local/bin/agoes
mkdir -p /usr/local/bin
cat << EOF > /usr/local/bin/agoes
#!/usr/bin/env bash
cd "${INSTALL_DIR}" && exec sudo python3 netinstall_tui.py "\$@"
EOF
chmod +x /usr/local/bin/agoes 2>/dev/null || true

echo ""
echo -e "${GREEN}======================================================================${NC}"
echo -e "${GREEN}   ✅ AGOES Netinstall TUI Installed Successfully!                   ${NC}"
echo -e "${GREEN}   Global Command Shortcut: 'sudo agoes'                             ${NC}"
echo -e "${GREEN}======================================================================${NC}"
echo ""

# Launch AGOES TUI immediately!
echo -e "${YELLOW}Launching AGOES Netinstall TUI Menu now...${NC}"
sleep 1
exec python3 netinstall_tui.py
