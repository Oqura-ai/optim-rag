import logging
import os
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
        # Use port 8080 for Docker compatibility
        port = int(os.getenv("MCP_PORT", 8080))
        host = os.getenv("MCP_HOST", "0.0.0.0")
        
        logger.info(f"Starting MCP server on {host}:{port}...")
        mcp.run(host=host, port=port)
        
except Exception as e:
    logger.error(f"Failed to start MCP server: {e}")
    raise
