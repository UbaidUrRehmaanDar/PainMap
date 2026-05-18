"""
Setup verification script for PainMap backend.
Checks all dependencies, API keys, and configurations.
"""
import os
import sys

def check_env_vars():
    """Check if environment variables are properly set."""
    print("\n🔍 Checking environment variables...")
    
    # Load .env file
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    parts = line.split("=", 1)
                    if len(parts) == 2:
                        key, val = parts[0].strip(), parts[1].strip()
                        os.environ[key] = val
    
    # Check Reddit credentials
    reddit_id = os.getenv("REDDIT_CLIENT_ID", "")
    reddit_secret = os.getenv("REDDIT_CLIENT_SECRET", "")
    
    if reddit_id.startswith("mock_") or not reddit_id:
        print("  ⚠️  REDDIT_CLIENT_ID is not set (using mock)")
    else:
        print(f"  ✓ REDDIT_CLIENT_ID: {reddit_id[:10]}...")
    
    if reddit_secret.startswith("mock_") or not reddit_secret:
        print("  ⚠️  REDDIT_CLIENT_SECRET is not set (using mock)")
    else:
        print(f"  ✓ REDDIT_CLIENT_SECRET: {reddit_secret[:10]}...")
    
    # Check Gemini API keys
    gemini_keys = []
    for i in range(1, 10):
        key = os.getenv(f"GEMINI_API_KEY_{i}", "")
        if key and not key.startswith("mock_"):
            gemini_keys.append(i)
            print(f"  ✓ GEMINI_API_KEY_{i}: {key[:15]}...")
        elif key.startswith("mock_"):
            print(f"  ⚠️  GEMINI_API_KEY_{i} is not set (using mock)")
    
    if not gemini_keys:
        print("  ❌ No valid Gemini API keys found!")
        return False
    else:
        print(f"  ✓ Found {len(gemini_keys)} valid Gemini API key(s)")
    
    return True

def check_dependencies():
    """Check if all required packages are installed."""
    print("\n🔍 Checking Python dependencies...")
    
    required = [
        "fastapi",
        "uvicorn",
        "praw",
        "google.generativeai",
        "pytrends",
        "httpx",
        "bs4",
        "pandas"
    ]
    
    missing = []
    for package in required:
        try:
            if package == "bs4":
                __import__("bs4")
            elif package == "google.generativeai":
                __import__("google.generativeai")
            else:
                __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ❌ {package} - NOT INSTALLED")
            missing.append(package)
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    return True

def check_file_structure():
    """Check if all required files and folders exist."""
    print("\n🔍 Checking file structure...")
    
    base = os.path.dirname(__file__)
    
    required_files = [
        "main.py",
        "requirements.txt",
        ".env",
        "services/__init__.py",
        "services/schemas.py",
        "services/gemini_client.py",
        "routers/__init__.py",
        "agents/__init__.py",
    ]
    
    missing = []
    for file_path in required_files:
        full_path = os.path.join(base, file_path)
        if os.path.exists(full_path):
            print(f"  ✓ {file_path}")
        else:
            print(f"  ❌ {file_path} - MISSING")
            missing.append(file_path)
    
    if missing:
        print(f"\n❌ Missing files: {', '.join(missing)}")
        return False
    
    return True

def test_gemini_client():
    """Test the Gemini client with key rotation."""
    print("\n🔍 Testing Gemini client...")
    
    try:
        from services.gemini_client import get_gemini_client
        
        client = get_gemini_client()
        print(f"  ✓ Gemini client initialized with {len(client.api_keys)} key(s)")
        print(f"  ✓ Using model: {client.model_name}")
        
        # Test a simple generation (only if real keys exist)
        if not client.api_keys[0].startswith("mock"):
            print("  🧪 Testing API call...")
            result = client.generate_content("Say 'Hello' in JSON format: {\"message\": \"...\"}")
            if result:
                print(f"  ✓ API call successful: {result[:50]}...")
            else:
                print("  ⚠️  API call returned None (may be rate limited)")
        else:
            print("  ⚠️  Skipping API test (mock keys detected)")
        
        return True
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False

def main():
    """Run all verification checks."""
    print("=" * 60)
    print("PainMap Backend Setup Verification")
    print("=" * 60)
    
    checks = [
        ("Dependencies", check_dependencies),
        ("File Structure", check_file_structure),
        ("Environment Variables", check_env_vars),
        ("Gemini Client", test_gemini_client),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ {name} check failed with error: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    
    all_passed = True
    for name, result in results:
        status = "✓ PASS" if result else "❌ FAIL"
        print(f"  {status}: {name}")
        if not result:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n✅ All checks passed! Backend is ready.")
        print("\nNext steps:")
        print("  1. Update .env with real API keys")
        print("  2. Run: uvicorn main:app --reload")
        print("  3. Visit: http://localhost:8000/health")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
