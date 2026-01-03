# QATI Startup Scripts

## Quick Start

### Start QATI (Interactive Mode)
```bash
./start_qati.sh
```
This will:
- Check and start Ollama if needed
- Start QATI server in the foreground
- Show live logs in the console
- Prompt to open web browser
- Allow Ctrl+C to stop cleanly

### Stop QATI
```bash
./stop_qati.sh
```

## Manual Commands (Old Way - No Longer Needed)

The following commands are now automated by `start_qati.sh`:
```bash
# ❌ No longer needed - use ./start_qati.sh instead
cd /home/milo/Documentos/DEV/QATI
source venv/bin/activate
PYTHONPATH=. python3 src/agno_app/qati_agno_agent.py
```

## Access Points

- **Web Interface**: http://localhost:7777
- **API Documentation**: http://localhost:7777/docs
- **Health Check**: http://localhost:7777/api/health

## Logs

- **Console**: Live logs appear in the terminal when using `./start_qati.sh`
- **Agent Logs**: `logs/agent.log`
- **API Logs**: `logs/api.log`
- **Database Logs**: `logs/database.log`
- **Error Logs**: `logs/errors.log`
