#!/usr/bin/env python3
"""
Environment validation utility for optim-rag MCP server.
Run this to check if all required environment variables are properly configured.
"""

import os
import sys
from dotenv import load_dotenv

def validate_environment():
    """Validate that all required environment variables are set."""
    load_dotenv()
    
    required_vars = [
        'QDRANT_URL',
        'COLLECTION_NAME',
        'DENSE_EMBEDDING_MODEL',
        'BM25_EMBEDDING_MODEL', 
        'LATE_INTERACTION_EMBEDDING_MODEL'
    ]
    
    optional_vars = [
        'MISTRAL_API_KEY',
        'OPENAI_API_KEY',
        'GEMINI_API_KEY',
        'DATA_FOLDER',
        'MCP_PORT',
        'MCP_HOST'
    ]
    
    print("🔍 Validating environment configuration...")
    print("=" * 50)
    
    # Check required variables
    missing_required = []
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing_required.append(var)
            print(f"❌ {var}: NOT SET")
        else:
            print(f"✅ {var}: {value}")
    
    print("\n📋 Optional variables:")
    print("-" * 30)
    
    # Check optional variables
    for var in optional_vars:
        value = os.getenv(var)
        if value:
            # Mask API keys for security
            if 'API_KEY' in var:
                masked_value = value[:8] + "..." if len(value) > 8 else "***"
                print(f"✅ {var}: {masked_value}")
            else:
                print(f"✅ {var}: {value}")
        else:
            print(f"⚠️  {var}: NOT SET (optional)")
    
    print("\n" + "=" * 50)
    
    if missing_required:
        print(f"❌ Missing required environment variables: {missing_required}")
        print("\n💡 To fix this:")
        print("1. Copy .env.example to .env")
        print("2. Fill in the required values")
        print("3. Run this script again")
        return False
    
    print("✅ All required environment variables are set!")
    
    # Additional checks
    print("\n🔧 Additional checks:")
    print("-" * 30)
    
    # Check Qdrant URL format
    qdrant_url = os.getenv('QDRANT_URL')
    if qdrant_url:
        if 'localhost' in qdrant_url:
            print("📍 Using localhost Qdrant (vanilla setup)")
        elif 'qdrant:' in qdrant_url:
            print("🐳 Using Docker service Qdrant (Docker setup)")
        else:
            print(f"🌐 Using custom Qdrant URL: {qdrant_url}")
    
    return True

def test_qdrant_connection():
    """Test connection to Qdrant server."""
    import requests
    
    qdrant_url = os.getenv('QDRANT_URL')
    if not qdrant_url:
        print("❌ QDRANT_URL not set, cannot test connection")
        return False
    
    try:
        # Test health endpoint
        health_url = f"{qdrant_url}/health"
        response = requests.get(health_url, timeout=5)
        
        if response.status_code == 200:
            print(f"✅ Qdrant connection successful: {health_url}")
            return True
        else:
            print(f"❌ Qdrant health check failed: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to Qdrant: {e}")
        print("💡 Make sure Qdrant is running:")
        print("   Docker: docker-compose up -d qdrant")
        print("   Local: Check if Qdrant service is started")
        return False

def main():
    """Main validation function."""
    print("🚀 optim-rag Environment Validator")
    print("=" * 50)
    
    # Validate environment variables
    env_valid = validate_environment()
    
    if env_valid:
        print("\n🌐 Testing Qdrant connection...")
        print("-" * 30)
        test_qdrant_connection()
    
    print("\n" + "=" * 50)
    if env_valid:
        print("🎉 Environment validation completed successfully!")
        print("You can now start the MCP server.")
    else:
        print("❌ Environment validation failed!")
        print("Please fix the issues above before starting the MCP server.")
        sys.exit(1)

if __name__ == "__main__":
    main()