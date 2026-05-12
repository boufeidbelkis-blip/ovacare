#!/usr/bin/env python3
"""
Simple startup script - just run the API
Usage: python run.py
"""

import os
import sys
import subprocess
from pathlib import Path

# Ensure we're in the right directory
root_dir = Path(__file__).parent
os.chdir(root_dir)

# Set environment variables
os.environ.setdefault("PYTHONUNBUFFERED", "1")

print("\n" + "="*70)
print("  🚀 Starting OvaCare API")
print("="*70)
print("\n📍 Loading environment from .env...")

# Load .env file
env_file = root_dir / ".env"
if env_file.exists():
    print(f"   ✓ Found .env at {env_file}")
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                key, value = line.split("=", 1)
                os.environ[key] = value
else:
    print(f"   ⚠ .env not found - using environment variables")
    print(f"   💡 Create it with: python setup_huggingface.py")

print(f"\n📍 Configuration:")
print(f"   API Host: 0.0.0.0")
print(f"   API Port: 8000")
print(f"   HF Org: {os.getenv('HF_ORG', 'not-set')}")
print(f"   Database: {os.getenv('DATABASE_URL', 'not-set').split('@')[1] if os.getenv('DATABASE_URL') else 'not-set'}")

print(f"\n📍 Starting API server...\n")
print("-" * 70 + "\n")

# Run uvicorn
try:
    subprocess.run([
        sys.executable, "-m", "uvicorn",
        "backend.app.main:app",
        "--host", "0.0.0.0",
        "--port", "8000",
        "--reload"
    ], cwd=str(root_dir))
except KeyboardInterrupt:
    print("\n\n" + "="*70)
    print("  ✓ API stopped")
    print("="*70 + "\n")
    sys.exit(0)
except Exception as e:
    print(f"\n✗ Error: {e}")
    sys.exit(1)
