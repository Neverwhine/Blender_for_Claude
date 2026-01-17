#!/bin/bash
# Installation script for Blender MCP Jewelry Design Tools
# For Linux and macOS

set -e

echo "=========================================="
echo "Blender MCP Jewelry Design - Installation"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check for Python 3.10+
echo "Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 10 ]); then
    echo -e "${RED}Error: Python 3.10+ is required. Found: $PYTHON_VERSION${NC}"
    echo "Please install Python 3.10 or later."
    exit 1
fi
echo -e "${GREEN}Python $PYTHON_VERSION detected${NC}"

# Check for pip
echo "Checking for pip..."
if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}Error: pip3 is not installed${NC}"
    exit 1
fi
echo -e "${GREEN}pip3 found${NC}"

# Install uv package manager
echo ""
echo "Installing uv package manager..."
if ! command -v uv &> /dev/null; then
    pip3 install uv
    echo -e "${GREEN}uv installed successfully${NC}"
else
    echo -e "${GREEN}uv already installed${NC}"
fi

# Install blender-mcp
echo ""
echo "Installing blender-mcp..."
uv pip install blender-mcp
echo -e "${GREEN}blender-mcp installed successfully${NC}"

# Get the script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(dirname "$SCRIPT_DIR")"
ADDON_PATH="$REPO_DIR/blender_addon/jewelry_mcp_addon.py"

# Check if Blender is installed
echo ""
echo "Checking for Blender..."
BLENDER_PATH=""

if command -v blender &> /dev/null; then
    BLENDER_PATH=$(which blender)
    echo -e "${GREEN}Blender found at: $BLENDER_PATH${NC}"
else
    # Check common installation paths
    if [ -d "/Applications/Blender.app" ]; then
        BLENDER_PATH="/Applications/Blender.app/Contents/MacOS/Blender"
    elif [ -d "$HOME/blender" ]; then
        BLENDER_PATH="$HOME/blender/blender"
    fi

    if [ -n "$BLENDER_PATH" ] && [ -f "$BLENDER_PATH" ]; then
        echo -e "${GREEN}Blender found at: $BLENDER_PATH${NC}"
    else
        echo -e "${YELLOW}Warning: Blender not found in PATH${NC}"
        echo "Please ensure Blender 3.6+ is installed"
    fi
fi

# Create user addon directory if needed
echo ""
echo "Setting up Blender addon..."

if [ "$(uname)" == "Darwin" ]; then
    # macOS
    BLENDER_ADDONS="$HOME/Library/Application Support/Blender/4.0/scripts/addons"
elif [ "$(uname)" == "Linux" ]; then
    # Linux
    BLENDER_ADDONS="$HOME/.config/blender/4.0/scripts/addons"
fi

# Try multiple Blender versions
for VERSION in "4.3" "4.2" "4.1" "4.0" "3.6"; do
    if [ "$(uname)" == "Darwin" ]; then
        TEST_PATH="$HOME/Library/Application Support/Blender/$VERSION/scripts/addons"
    else
        TEST_PATH="$HOME/.config/blender/$VERSION/scripts/addons"
    fi

    if [ -d "$(dirname "$TEST_PATH")" ]; then
        BLENDER_ADDONS="$TEST_PATH"
        break
    fi
done

mkdir -p "$BLENDER_ADDONS"
cp "$ADDON_PATH" "$BLENDER_ADDONS/"
echo -e "${GREEN}Addon copied to: $BLENDER_ADDONS${NC}"

# Configure Claude Code MCP
echo ""
echo "Configuring Claude Code MCP..."

# Check if claude command exists
if command -v claude &> /dev/null; then
    claude mcp add blender-jewelry -- uvx blender-mcp
    echo -e "${GREEN}Claude Code MCP configured${NC}"
else
    echo -e "${YELLOW}Claude Code CLI not found${NC}"
    echo "You'll need to manually configure MCP. See README for instructions."
fi

echo ""
echo "=========================================="
echo -e "${GREEN}Installation Complete!${NC}"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Open Blender"
echo "2. Go to Edit > Preferences > Add-ons"
echo "3. Enable 'Jewelry MCP Server' addon"
echo "4. In 3D View, press N to open sidebar"
echo "5. Find 'Jewelry MCP' tab and click 'Start Server'"
echo "6. Open Claude Code and use /mcp to verify connection"
echo ""
echo "Addon location: $BLENDER_ADDONS/jewelry_mcp_addon.py"
echo ""
