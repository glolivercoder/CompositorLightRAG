import os
import sys
import httpx
import asyncio
from pathlib import Path
from dotenv import load_dotenv

def test_openrouter_connection(api_key):
    """Test connection to OpenRouter API"""
    async def _test():
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "HTTP-Referer": "https://github.com/HKUDS/LightRAG",
                    },
                    json={
                        "model": "openai/gpt-3.5-turbo",
                        "messages": [{"role": "user", "content": "Hello"}]
                    }
                )
                if response.status_code == 200:
                    print("[OK] OpenRouter connection successful")
                    return True
                else:
                    print(f"[ERROR] Failed to connect to OpenRouter: {response.status_code}")
                    return False
        except Exception as e:
            print(f"[ERROR] Error connecting to OpenRouter: {str(e)}")
            return False
    
    return asyncio.run(_test())

def test_gemini_connection(api_key):
    """Test connection to Gemini API"""
    async def _test():
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={api_key}",
                    json={
                        "contents": [{"parts": [{"text": "Test"}]}]
                    }
                )
                if response.status_code == 200:
                    print("[OK] Gemini connection successful")
                    return True
                else:
                    print(f"[ERROR] Failed to connect to Gemini: {response.status_code}")
                    return False
        except Exception as e:
            print(f"[ERROR] Error connecting to Gemini: {str(e)}")
            return False
    
    return asyncio.run(_test())

def test_obsidian_connection(vault_path):
    """Test connection to Obsidian vault"""
    try:
        vault_dir = Path(vault_path)
        if not vault_dir.exists():
            print(f"[ERROR] Obsidian vault not found at {vault_path}")
            return False
            
        # Create a test file
        test_file = vault_dir / "test_connection.md"
        test_file.write_text("# Test Connection\nThis is a test file.", encoding="utf-8")
        test_file.unlink()  # Remove test file
        
        print("[OK] Obsidian vault access confirmed")
        return True
    except Exception as e:
        print(f"[ERROR] Error accessing Obsidian vault: {str(e)}")
        return False

def run_tests():
    # Load environment variables
    load_dotenv()
    
    # Get API keys and paths
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
    obsidian_vault_path = os.getenv("OBSIDIAN_VAULT_PATH")
    
    # Check if all required variables are set
    if not all([gemini_api_key, openrouter_api_key, obsidian_vault_path]):
        print("[ERROR] Please set all required environment variables")
        sys.exit(1)
    
    # Test all connections
    test_results = [
        test_openrouter_connection(openrouter_api_key),
        test_gemini_connection(gemini_api_key),
        test_obsidian_connection(obsidian_vault_path)
    ]
    
    print("\nTest Results:")
    for result in test_results:
        print(f"- {result}")
        
    if all(test_results):
        print("\n[OK] All connections successful")
        return True
    else:
        print("\n[ERROR] Some connections failed")
        return False

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
