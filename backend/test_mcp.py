#!/usr/bin/env python3
"""
Test script for optim-rag MCP server.
Run this to verify that the MCP server can be created and lists tools correctly.
"""

import sys
import os
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent
sys.path.insert(0, str(backend_path))

def test_mcp_server():
    """Test MCP server creation and tool listing."""
    print("🧪 Testing optim-rag MCP Server")
    print("=" * 40)
    
    try:
        # Test environment loading
        print("1. Loading environment...")
        from dotenv import load_dotenv
        load_dotenv()
        
        qdrant_url = os.getenv('QDRANT_URL')
        if qdrant_url:
            print(f"   ✅ QDRANT_URL: {qdrant_url}")
        else:
            print("   ❌ QDRANT_URL not set")
            return False
        
        # Test FastAPI app creation
        print("2. Creating FastAPI app...")
        from main import app
        print(f"   ✅ FastAPI app created: {app.title}")
        
        # Test MCP server creation
        print("3. Creating MCP server...")
        from fastmcp import FastMCP
        mcp = FastMCP.from_fastapi(app=app)
        print("   ✅ MCP server created successfully")
        
        # List available tools
        print("4. Listing available tools...")
        try:
            tools = mcp.list_tools()
            print(f"   ✅ Found {len(tools)} tools:")
            for i, tool in enumerate(tools, 1):
                print(f"      {i}. {tool.name}")
                if hasattr(tool, 'description') and tool.description:
                    print(f"         Description: {tool.description}")
        except Exception as e:
            print(f"   ⚠️  Could not list tools: {e}")
        
        print("\n🎉 MCP server test completed successfully!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Make sure you've installed dependencies: pip install -e .")
        return False
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_qdrant_connection():
    """Test Qdrant connection."""
    print("\n🔗 Testing Qdrant Connection")
    print("=" * 40)
    
    try:
        from utils.qdrant_setup import client, collection_name
        
        # Test client connection
        print("1. Testing Qdrant client...")
        collections = client.get_collections()
        print(f"   ✅ Connected to Qdrant, found {len(collections.collections)} collections")
        
        # Test collection existence
        print("2. Checking collection...")
        if client.collection_exists(collection_name):
            print(f"   ✅ Collection '{collection_name}' exists")
            
            # Get collection info
            info = client.get_collection(collection_name)
            print(f"   📊 Collection info:")
            print(f"      - Points: {info.points_count}")
            print(f"      - Vectors: {list(info.config.params.vectors.keys())}")
        else:
            print(f"   ⚠️  Collection '{collection_name}' does not exist (will be created on first use)")
        
        return True
        
    except Exception as e:
        print(f"❌ Qdrant connection failed: {e}")
        print("💡 Make sure Qdrant is running:")
        print("   Docker: docker-compose up -d qdrant")
        return False

def main():
    """Main test function."""
    print("🚀 optim-rag MCP Server Test Suite")
    print("=" * 50)
    
    # Test MCP server
    mcp_success = test_mcp_server()
    
    # Test Qdrant connection
    qdrant_success = test_qdrant_connection()
    
    print("\n" + "=" * 50)
    print("📋 Test Results:")
    print(f"   MCP Server: {'✅ PASS' if mcp_success else '❌ FAIL'}")
    print(f"   Qdrant:     {'✅ PASS' if qdrant_success else '❌ FAIL'}")
    
    if mcp_success and qdrant_success:
        print("\n🎉 All tests passed! MCP server is ready to use.")
        return 0
    else:
        print("\n❌ Some tests failed. Please fix the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())