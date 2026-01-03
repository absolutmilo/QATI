#!/bin/bash
# QATI Shutdown Script

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

PROJECT_DIR="/home/milo/Documentos/DEV/QATI"
QATI_PID_FILE="$PROJECT_DIR/.qati_server.pid"

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     Stopping QATI Platform...         ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
echo ""

# Stop QATI server
if [ -f "$QATI_PID_FILE" ]; then
    PID=$(cat "$QATI_PID_FILE")
    echo -e "${BLUE}→${NC} Stopping QATI server (PID: $PID)..."
    kill "$PID" 2>/dev/null || true
    rm -f "$QATI_PID_FILE"
    echo -e "${GREEN}✓${NC} QATI server stopped"
else
    echo -e "${YELLOW}⚠${NC} QATI server is not running"
fi

# Ask about Ollama
read -p "$(echo -e ${YELLOW}Stop Ollama service too? [y/N]:${NC} )" -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${BLUE}→${NC} Stopping Ollama service..."
    sudo systemctl stop ollama
    echo -e "${GREEN}✓${NC} Ollama service stopped"
fi

# Ask about Database
read -p "$(echo -e ${YELLOW}Stop database too? [y/N]:${NC} )" -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${BLUE}→${NC} Stopping database..."
    cd "$PROJECT_DIR"
    docker-compose stop qati_db
    echo -e "${GREEN}✓${NC} Database stopped"
fi

echo ""
echo -e "${GREEN}✓ QATI Platform stopped${NC}"
