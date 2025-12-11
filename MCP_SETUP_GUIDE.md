# MCP Server Setup and Troubleshooting Guide

## Overview

The **MCP (Model Context Protocol)** server enables **AI-assisted coding clients** (like Cursor, GitHub Copilot, or VSCode) to directly access optim-rag's vectorstore endpoints as tools.

**Note:** MCP integration is currently **in prototype stage** — features may change in future versions.

## Identified Issues and Fixes

### 🐛 **Bug #1: Port Configuration Mismatch**
- **Issue**: Docker compose exposes MCP server on port 8080, but the MCP server doesn't bind to it
- **Location**: `docker-compose.yaml` vs `backend/mcp_server.py`
- **Status**: Needs fix in `mcp_server.py`

### 🐛 **Bug #2: Environment Variable Inconsistency**
- **Issue**: Docker compose uses different env files for backend vs MCP
- **Location**: `docker-compose.yaml` (`.env` vs `./backend/.env`)
- **Impact**: Missing environment variables in MCP mode

### 🐛 **Bug #3: Missing Error Handling**
- **Issue**: MCP server has no error handling or logging
- **Impact**: Silent failures when FastAPI app fails to start

### 🐛 **Bug #4: Qdrant URL Configuration**
- **Issue**: Default Qdrant URL uses Docker service name
- **Impact**: Won't work for vanilla/local MCP setup

### 🐛 **Bug #5: Missing MCP Dependencies Documentation**
- **Issue**: README doesn't mention `fastmcp` requirement clearly
- **Impact**: Users might not have required dependency

## Prerequisites for MCP

Ensure you have:
- **Python 3.13+** with `fastmcp` installed (included in `pyproject.toml`)
- **Qdrant** running (either via Docker or locally)
- **Environment variables** properly configured

## Environment Configuration

**Important:** MCP server requires different Qdrant URLs depending on your setup:

```bash
# For Docker setup (use service name)
QDRANT_URL=http://qdrant:6333

# For vanilla/local setup (use localhost)
QDRANT_URL=http://localhost:6333
```

Copy and configure your environment:
```bash
cp .env.example .env
# Edit .env with your API keys and correct QDRANT_URL
cp .env ./backend/.env  # Ensure backend has the same config
```

## MCP Client Configuration

### For Cursor Editor

Create an MCP configuration file inside your project root:

```bash
mkdir .cursor
# Windows
New-Item -Path ".cursor\mcp.json" -ItemType File
# Linux/Mac  
touch .cursor/mcp.json
```

Add this configuration:

```json
{
  "mcpServers": {
    "optim-rag": {
      "command": "python",
      "args": ["backend/mcp_server.py"],
      "cwd": "${workspaceFolder}",
      "envFile": "${workspaceFolder}/.env",
      "description": "optim-rag vectorstore MCP server"
    }
  }
}
```

### For VSCode with MCP Extension

Create the config file:

```bash
mkdir .vscode
# Windows
New-Item -Path ".vscode\mcp.json" -ItemType File
# Linux/Mac
touch .vscode/mcp.json
```

Add this configuration:

```json
{
  "servers": {
    "optim-rag": {
      "command": "${workspaceFolder}/backend/.venv/Scripts/python.exe",
      "args": ["mcp_server.py"],
      "cwd": "${workspaceFolder}/backend",
      "envFile": "${workspaceFolder}/.env"
    }
  }
}
```

## Running the MCP Server

### Option 1: Vanilla Setup (Recommended for Development)

1. **Start Qdrant first:**
```bash
docker-compose up -d qdrant
```

2. **Activate your Python environment:**
```bash
cd backend
# Windows
.\.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate
```

3. **Run the MCP server:**
```bash
python mcp_server.py
```

### Option 2: Docker Setup

```bash
# Run MCP server with Qdrant
docker-compose up mcp qdrant --build

# Or run everything including main app
docker-compose up --build
```

## Available MCP Tools

Once connected, your MCP client will have access to these optim-rag tools:

| Tool | Description | Parameters |
|------|-------------|------------|
| `GET /api/sessions` | List all sessions | None |
| `POST /api/sessions` | Create new session | `archive` (file), `session_name` |
| `GET /api/chunks/{session_id}` | Get chunks for session | `session_id` |
| `POST /api/chunks/update` | Update chunks | `ChunkUpdateRequest` |
| `POST /api/chat/send` | Send chat query | `SendChatRequest` |
| `DELETE /api/session/{session_id}` | Delete session | `session_id` |

## Troubleshooting MCP Setup

### 1. **MCP Server Won't Start**

```bash
# Check if Qdrant is running
curl http://localhost:6333/health

# Verify environment variables
cd backend
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('QDRANT_URL:', os.getenv('QDRANT_URL'))"

# Check FastMCP installation
python -c "import fastmcp; print('FastMCP version:', fastmcp.__version__)"
```

### 2. **Connection Issues**

- **Docker setup**: Use `QDRANT_URL=http://qdrant:6333`
- **Vanilla setup**: Use `QDRANT_URL=http://localhost:6333`
- Ensure Qdrant is accessible: `curl http://localhost:6333/collections`

### 3. **MCP Client Can't Connect**

- Verify the `cwd` path in your MCP config points to the correct directory
- Check that `envFile` path is correct and contains required variables
- Ensure Python path is correct (especially on Windows: `.venv/Scripts/python.exe`)

### 4. **Missing Dependencies**

```bash
cd backend
pip install -e .  # Installs all dependencies including fastmcp
```

### 5. **Port Conflicts**

If you get port conflicts:
- Check if another service is using port 8080 (for Docker MCP)
- Use `netstat -an | findstr :8080` (Windows) or `lsof -i :8080` (Linux/Mac)

## Testing MCP Integration

You can test the MCP server manually:

```bash
# Test if server responds
cd backend
python -c "
from mcp_server import mcp
print('MCP server created successfully')
print('Available tools:', [tool.name for tool in mcp.list_tools()])
"
```

## Common Error Messages and Solutions

### Error: "ModuleNotFoundError: No module named 'fastmcp'"
**Solution**: Install dependencies
```bash
cd backend
pip install -e .
```

### Error: "Connection refused to Qdrant"
**Solution**: Check Qdrant URL and ensure service is running
```bash
# For Docker
docker-compose up -d qdrant

# Check status
curl http://localhost:6333/health
```

### Error: "Environment variable not found"
**Solution**: Ensure `.env` file exists and contains required variables
```bash
cp .env.example .env
# Edit .env with your values
```

## Recommended Fixes for Developers

### Fix 1: Improve MCP Server Error Handling

Update `backend/mcp_server.py`:
```python
import logging
from fastmcp import FastMCP
from main import app

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    # Convert to MCP server
    mcp = FastMCP.from_fastapi(app=app)
    logger.info("MCP server created successfully")
    
    # Run the MCP server
    if __name__ == "__main__":
        logger.info("Starting MCP server...")
        mcp.run(host="0.0.0.0", port=8080)
        
except Exception as e:
    logger.error(f"Failed to start MCP server: {e}")
    raise
```

### Fix 2: Standardize Environment Files

Update `docker-compose.yaml` to use consistent env file:
```yaml
mcp:
  build:
    context: ./backend
  container_name: mcp_server
  restart: always
  ports:
    - "8080:8080"
  env_file:
    - .env  # Use same env file as backend
  environment:
    RUN_MODE: mcp
  depends_on:
    - qdrant
```

### Fix 3: Add Environment Validation

Create `backend/validate_env.py`:
```python
import os
from dotenv import load_dotenv

def validate_environment():
    load_dotenv()
    
    required_vars = [
        'QDRANT_URL',
        'COLLECTION_NAME',
        'DENSE_EMBEDDING_MODEL',
        'BM25_EMBEDDING_MODEL',
        'LATE_INTERACTION_EMBEDDING_MODEL'
    ]
    
    missing = [var for var in required_vars if not os.getenv(var)]
    
    if missing:
        raise ValueError(f"Missing required environment variables: {missing}")
    
    print("✅ All required environment variables are set")
    return True

if __name__ == "__main__":
    validate_environment()
```

## Important Notes

- Ensure Qdrant is running before starting the MCP server
- Use the correct environment file path in your MCP client config
- The MCP server exposes the same FastAPI endpoints as the main application
- For production use, consider adding authentication and rate limiting
- MCP integration is experimental and may have breaking changes