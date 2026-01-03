#!/bin/bash
# Script to fix Ollama systemd service configuration permanently
# This ensures Ollama always uses /srv/ollama/models

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Ollama Configuration Fix Script     ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo -e "${YELLOW}This script needs sudo privileges to modify systemd files.${NC}"
    echo -e "${YELLOW}It will prompt for your password.${NC}"
    echo ""
fi

# Backup current configuration
echo -e "${BLUE}→${NC} Backing up current configuration..."
sudo cp /etc/systemd/system/ollama.service /etc/systemd/system/ollama.service.backup.$(date +%Y%m%d_%H%M%S)
echo -e "${GREEN}✓${NC} Backup created"

# Update the main service file
echo -e "${BLUE}→${NC} Updating /etc/systemd/system/ollama.service..."
sudo sed -i 's|Environment="OLLAMA_MODELS=/media/milo/3be97e85-9c9d-4c50-abde-1a574c23ee7e/ollama/models"|Environment="OLLAMA_MODELS=/srv/ollama/models"|g' /etc/systemd/system/ollama.service
echo -e "${GREEN}✓${NC} Service file updated"

# Verify override.conf exists and is correct
echo -e "${BLUE}→${NC} Verifying override.conf..."
if [ -f /etc/systemd/system/ollama.service.d/override.conf ]; then
    if grep -q "OLLAMA_MODELS=/srv/ollama/models" /etc/systemd/system/ollama.service.d/override.conf; then
        echo -e "${GREEN}✓${NC} override.conf is correct"
    else
        echo -e "${YELLOW}⚠${NC} override.conf needs updating"
        sudo mkdir -p /etc/systemd/system/ollama.service.d
        sudo tee /etc/systemd/system/ollama.service.d/override.conf > /dev/null << 'EOF'
[Service]
Environment="OLLAMA_HOST=0.0.0.0:11434"
Environment="OLLAMA_MODELS=/srv/ollama/models"
EOF
        echo -e "${GREEN}✓${NC} override.conf updated"
    fi
else
    echo -e "${YELLOW}⚠${NC} override.conf doesn't exist, creating it..."
    sudo mkdir -p /etc/systemd/system/ollama.service.d
    sudo tee /etc/systemd/system/ollama.service.d/override.conf > /dev/null << 'EOF'
[Service]
Environment="OLLAMA_HOST=0.0.0.0:11434"
Environment="OLLAMA_MODELS=/srv/ollama/models"
EOF
    echo -e "${GREEN}✓${NC} override.conf created"
fi

# Reload systemd
echo -e "${BLUE}→${NC} Reloading systemd daemon..."
sudo systemctl daemon-reload
echo -e "${GREEN}✓${NC} Systemd reloaded"

# Restart Ollama
echo -e "${BLUE}→${NC} Restarting Ollama service..."
sudo systemctl restart ollama.service
sleep 3

# Verify Ollama is running
if systemctl is-active --quiet ollama; then
    echo -e "${GREEN}✓${NC} Ollama service is running"
else
    echo -e "${RED}✗${NC} Ollama service failed to start!"
    echo -e "${YELLOW}  Check logs with: sudo journalctl -u ollama.service -n 50${NC}"
    exit 1
fi

# Verify models are accessible
echo -e "${BLUE}→${NC} Verifying models..."
sleep 2

if ollama list | grep -q "gemma2:9b"; then
    echo -e "${GREEN}✓${NC} gemma2:9b model found"
else
    echo -e "${YELLOW}⚠${NC} gemma2:9b model not found"
fi

if ollama list | grep -q "nomic-embed-text"; then
    echo -e "${GREEN}✓${NC} nomic-embed-text model found"
else
    echo -e "${YELLOW}⚠${NC} nomic-embed-text model not found"
fi

# Preload gemma2:9b model into memory
echo -e "${BLUE}→${NC} Preloading gemma2:9b model into memory..."
if echo "" | timeout 10 ollama run gemma2:9b > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} gemma2:9b model loaded successfully"
else
    echo -e "${YELLOW}⚠${NC} Could not preload model (this is not critical)"
fi

echo ""
echo -e "${GREEN}╔════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   Configuration Updated Successfully!  ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════╝${NC}"
echo ""
echo -e "${CYAN}Current configuration:${NC}"
systemctl cat ollama.service | grep "OLLAMA_MODELS"
echo ""
echo -e "${GREEN}Ollama will now permanently use /srv/ollama/models${NC}"
