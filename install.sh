#!/bin/bash

# Network Uptime Monitor - Installation Script
# Supports Linux, macOS, and Windows (Git Bash/WSL)

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Print banner
echo -e "${CYAN}"
echo "╔══════════════════════════════════════════╗"
echo "║     Network Uptime Monitor Installer     ║"
echo "╚══════════════════════════════════════════╝"
echo -e "${NC}"

# Detect OS
OS="$(uname -s)"
case "$OS" in
    Linux*)     PLATFORM="Linux";;
    Darwin*)    PLATFORM="macOS";;
    CYGWIN*|MINGW*|MSYS*) PLATFORM="Windows";;
    *)          PLATFORM="Unknown";;
esac

echo -e "${BLUE}[INFO]${NC} Detected platform: ${GREEN}$PLATFORM${NC}"
echo

# Check Python installation
echo -e "${BLUE}[INFO]${NC} Checking Python installation..."

PYTHON_CMD=""
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo -e "${RED}[ERROR]${NC} Python is not installed!"
    echo
    echo "Please install Python 3.7 or higher:"
    echo "  Ubuntu/Debian: sudo apt-get install python3 python3-venv python3-pip"
    echo "  macOS:        brew install python3"
    echo "  Windows:      https://www.python.org/downloads/"
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}[OK]${NC} Found $PYTHON_CMD version $PYTHON_VERSION"
echo

# Check Python version
PYTHON_MAJOR=$($PYTHON_CMD -c 'import sys; print(sys.version_info[0])')
PYTHON_MINOR=$($PYTHON_CMD -c 'import sys; print(sys.version_info[1])')

if [ "$PYTHON_MAJOR" -lt 3 ] || [ "$PYTHON_MAJOR" -eq 3 -a "$PYTHON_MINOR" -lt 7 ]; then
    echo -e "${RED}[ERROR]${NC} Python 3.7 or higher is required!"
    echo "Current version: $PYTHON_VERSION"
    exit 1
fi

echo -e "${GREEN}[OK]${NC} Python version is compatible"
echo

# Create virtual environment
echo -e "${BLUE}[INFO]${NC} Creating virtual environment..."

if [ -d ".venv" ]; then
    echo -e "${YELLOW}[WARN]${NC} Virtual environment already exists"
    read -p "Recreate? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf .venv
        echo -e "${BLUE}[INFO]${NC} Removed existing virtual environment"
    else
        echo -e "${BLUE}[INFO]${NC} Using existing virtual environment"
    fi
fi

if [ ! -d ".venv" ]; then
    $PYTHON_CMD -m venv .venv
    echo -e "${GREEN}[OK]${NC} Virtual environment created"
fi
echo

# Activate virtual environment
echo -e "${BLUE}[INFO]${NC} Activating virtual environment..."

if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
else
    echo -e "${RED}[ERROR]${NC} Could not find activation script"
    exit 1
fi

echo -e "${GREEN}[OK]${NC} Virtual environment activated"
echo

# Install dependencies
echo -e "${BLUE}[INFO]${NC} Installing dependencies..."

# Upgrade pip
pip install --upgrade pip -q

# Install requirements (none needed, but keep for future)
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt -q
    echo -e "${GREEN}[OK]${NC} Dependencies installed"
else
    echo -e "${YELLOW}[WARN]${NC} No requirements.txt found (using standard library only)"
fi
echo

# Create necessary directories
echo -e "${BLUE}[INFO]${NC} Setting up directories..."
mkdir -p logs
echo -e "${GREEN}[OK]${NC} Directories created"
echo

# Make scripts executable
echo -e "${BLUE}[INFO]${NC} Setting permissions..."
chmod +x main.py 2>/dev/null || true
echo -e "${GREEN}[OK]${NC} Permissions set"
echo

# Create desktop shortcut (Linux only)
if [ "$PLATFORM" = "Linux" ]; then
    echo -e "${BLUE}[INFO]${NC} Creating desktop shortcut..."
    
    DESKTOP_FILE="$HOME/.local/share/applications/netdevice.desktop"
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    
    cat > "$DESKTOP_FILE" << DESKTOPEOF
[Desktop Entry]
Name=Network Uptime Monitor
Comment=Real-time network device monitoring
Exec=$SCRIPT_DIR/.venv/bin/python3 $SCRIPT_DIR/main.py
Path=$SCRIPT_DIR
Terminal=true
Type=Application
Categories=Network;Monitor;
Icon=network-server
DESKTOPEOF
    
    chmod +x "$DESKTOP_FILE"
    echo -e "${GREEN}[OK]${NC} Desktop shortcut created"
    
    # Create symlink in PATH
    if [ -d "$HOME/.local/bin" ]; then
        ln -sf "$SCRIPT_DIR/run.sh" "$HOME/.local/bin/netdevice" 2>/dev/null || true
        echo -e "${GREEN}[OK]${NC} Command 'netdevice' added to PATH"
    fi
    echo
fi

# Create run script
cat > run.sh << 'RUNEOF'
#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/.venv/bin/activate" 2>/dev/null || source "$SCRIPT_DIR/.venv/Scripts/activate" 2>/dev/null
python3 "$SCRIPT_DIR/main.py" "$@"
RUNEOF

chmod +x run.sh
echo -e "${GREEN}[OK]${NC} Run script created (./run.sh)"
echo

# Installation complete
echo -e "${CYAN}╔══════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║       Installation Complete! 🎉          ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════╝${NC}"
echo
echo -e "${GREEN}To start monitoring:${NC}"
echo
echo -e "  ${YELLOW}Option 1:${NC} ./run.sh"
echo -e "  ${YELLOW}Option 2:${NC} source .venv/bin/activate && python3 main.py"
if [ "$PLATFORM" = "Linux" ] && [ -d "$HOME/.local/bin" ]; then
    echo -e "  ${YELLOW}Option 3:${NC} netdevice"
fi
echo
echo -e "${BLUE}Quick Start Guide:${NC}"
echo "  1. Select 'Add Device' from menu"
echo "  2. Enter IP address (e.g., 192.168.1.1)"
echo "  3. Enter device name (e.g., Router)"
echo "  4. Select 'View Dashboard' to monitor"
echo
echo -e "${YELLOW}Tip:${NC} Press 'h' in dashboard for keyboard shortcuts"
echo

# Optional: Start the monitor immediately
read -p "Start monitoring now? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 main.py
fi
