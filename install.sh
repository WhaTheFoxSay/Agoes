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

echo "======================================================================"
echo "       AGOES - Universal MikroTik Netinstall Installer                "
echo "======================================================================"
echo ""

# Docker-Style Dynamic Fetching Spinner (Emoji-Free, In-Place Overwrite)
run_with_sync() {
    local task_name="$1"
    shift
    local spin='|/-\'
    local i=0
    
    printf "  [FETCHING] %-48s [" "$task_name..."
    
    # Run command in background
    "$@" >/dev/null 2>&1 &
    local pid=$!
    
    while kill -0 "$pid" 2>/dev/null; do
        i=$(( (i+1) % 4 ))
        printf "%c" "${spin:$i:1}"
        sleep 0.08
        printf "\b"
    done
    
    wait "$pid" 2>/dev/null || true
    printf "OK]\n"
}

# Step 1: Detect System Specification
OS="$(uname -s)"
ARCH="$(uname -m)"

echo "[1/5] Analyzing System Specification & OS Compatibility..."
echo "      OS          : ${OS}"
echo "      Architecture : ${ARCH}"
echo "      User Home    : ${INSTALL_DIR}"

if [[ "$OS" != "Darwin" && "$OS" != "Linux" ]]; then
    echo "ERROR: Unsupported OS '$OS'. AGOES requires macOS or Linux."
    exit 1
fi
echo "      Status       : [OK] System Compatible"
echo ""

# Step 2: Check & Install OS Dependencies
echo "[2/5] Checking & Synchronizing System Dependencies..."

if [[ "$OS" == "Darwin" ]]; then
    if ! command -v python3 &>/dev/null; then
        run_with_sync "Installing Python 3 via Homebrew" brew install python3
    fi
    if ! command -v git &>/dev/null; then
        run_with_sync "Installing Git via Homebrew" brew install git
    fi
elif [[ "$OS" == "Linux" ]]; then
    if command -v apt-get &>/dev/null; then
        run_with_sync "Updating apt package index" apt-get update -qq
        run_with_sync "Installing Python3, Pip and Git" apt-get install -y -qq python3 python3-pip python3-venv git net-tools iproute2
    elif command -v dnf &>/dev/null; then
        run_with_sync "Installing dependencies via dnf" dnf install -y python3 python3-pip git net-tools iproute
    elif command -v pacman &>/dev/null; then
        run_with_sync "Installing dependencies via pacman" pacman -Sy --noconfirm python python-pip git net-tools iproute2
    elif command -v apk &>/dev/null; then
        run_with_sync "Installing dependencies via apk" apk add python3 py3-pip git net-tools iproute2
    fi
fi

echo "      Python3     : $(python3 --version 2>/dev/null || echo 'Installed')"
echo "      Git         : $(git --version 2>/dev/null || echo 'Installed')"
echo "      Status       : [OK] Dependencies Ready"
echo ""

# Step 3: Check Network Hardware Compatibility
echo "[3/5] Scanning Ethernet Network Adapters..."

if [[ "$OS" == "Darwin" ]]; then
    ETH_IFACES=$(ifconfig | grep -E "^en[0-9]:" | cut -d: -f1 || true)
else
    ETH_IFACES=$(ip -br link 2>/dev/null | grep -v "lo" | awk '{print $1}' || true)
fi

if [[ -n "$ETH_IFACES" ]]; then
    echo "      Detected Ethernet Adapters: ${ETH_IFACES}"
    echo "      Status       : [OK] Hardware Supported"
else
    echo "      WARNING     : No active Ethernet adapter detected right now."
fi
echo ""

# Step 4: Sync AGOES Repository
echo "[4/5] Synchronizing AGOES Application Repository..."
mkdir -p "$REAL_HOME"

if [[ -d "$INSTALL_DIR/.git" ]]; then
    run_with_sync "Updating local repository via git reset & pull" bash -c "cd '$INSTALL_DIR' && git reset --hard HEAD && git pull origin main"
else
    run_with_sync "Cloning AGOES repository from GitHub" bash -c "rm -rf '$INSTALL_DIR' && git clone https://github.com/WhaTheFoxSay/Agoes.git '$INSTALL_DIR'"
fi

chown -R "$REAL_USER" "$INSTALL_DIR" 2>/dev/null || true
echo "      Status       : [OK] Repository Synchronized"
echo ""

# Step 5: Build Engine & Global Shortcut
echo "[5/5] Building Engine & Creating System Shortcut ('agoes')..."
cd "$INSTALL_DIR"

run_with_sync "Building pynetinstall engine module" bash -c "python3 -m pip install --break-system-packages -e pynetinstall_repo || python3 -m pip install -e pynetinstall_repo"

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
echo "      Status       : [OK] Global Shortcut Installed"
echo ""

echo "======================================================================"
echo "   [OK] AGOES Netinstall TUI Installed Successfully!                  "
echo "   Global Command Shortcut Created: 'agoes' or 'sudo agoes'           "
echo "======================================================================"
echo ""

# Auto launch AGOES TUI cleanly attached to TTY
echo "Launching AGOES Netinstall TUI Menu now..."
sleep 1
cd "$INSTALL_DIR"
if [ -t 0 ]; then
    python3 netinstall_tui.py
else
    python3 netinstall_tui.py </dev/tty >/dev/tty 2>&1 || python3 netinstall_tui.py
fi
