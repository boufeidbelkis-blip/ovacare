#!/usr/bin/env python3
"""
Interactive Hugging Face Deployment Setup
Guides you through the deployment process step by step
"""

import os
import sys
from pathlib import Path
import json

def print_header(text):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def print_step(num, text):
    print(f"\n📍 STEP {num}: {text}")
    print("-" * 60)

def prompt(question: str, default: str = None) -> str:
    """Get user input with optional default"""
    if default:
        prompt_text = f"{question} [{default}]: "
    else:
        prompt_text = f"{question}: "
    
    response = input(prompt_text).strip()
    return response or default

def check_file_exists(path: str) -> bool:
    """Check if a file exists"""
    return Path(path).exists()

def main():
    print_header("🚀 OvaCare Hugging Face Deployment Setup")
    print("This script will guide you through deploying models to Hugging Face")
    print("and integrating them with your API.\n")
    
    # Step 1: Check prerequisites
    print_step(1, "Checking Prerequisites")
    
    try:
        import huggingface_hub
        print("✓ huggingface_hub installed")
    except ImportError:
        print("✗ huggingface_hub not installed")
        print("Run: pip install -r backend/requirements.txt")
        return 1
    
    try:
        import torch
        print("✓ PyTorch installed")
    except ImportError:
        print("✗ PyTorch not installed")
        print("Run: pip install torch torchvision")
        return 1
    
    # Step 2: Get HF credentials
    print_step(2, "Hugging Face Credentials")
    print("You need a Hugging Face account to deploy models.")
    print("1. Create account: https://huggingface.co/join")
    print("2. Get token: https://huggingface.co/settings/tokens")
    print("3. Create organization (optional): https://huggingface.co/organizations/new\n")
    
    hf_org = prompt("Enter your HF username or organization", "my-org")
    hf_token = prompt("Enter your HF access token (write permission)")
    
    if not hf_token:
        print("✗ HF token required")
        return 1
    
    print(f"✓ Using HF org: {hf_org}")
    
    # Step 3: Verify models exist
    print_step(3, "Verifying Model Files")
    
    models = {
        "Acne Model": "models/Asma_Acne/acne_mobilenet_v2_phase2.pth",
        "PCOS Image Model": "models/wajd/image/resnet50_layer234_best (1).pt",
        "PCOS Tabular Model": "models/wajd/tabular/best_rf_model.pkl",
        "Treatment Model": "models/Belkis_treatment/best_xgboost_model.pkl",
    }
    
    all_exist = True
    for name, path in models.items():
        if check_file_exists(path):
            print(f"✓ {name}: {path}")
        else:
            print(f"✗ {name}: NOT FOUND at {path}")
            all_exist = False
    
    if not all_exist:
        print("\n⚠ Some model files are missing!")
        cont = prompt("Continue anyway? (yes/no)", "no")
        if cont.lower() != "yes":
            return 1
    
    # Step 4: Create .env file
    print_step(4, "Creating Environment Configuration")
    
    env_content = f"""# Hugging Face Configuration
HF_ORG={hf_org}
HF_TOKEN={hf_token}
HF_CACHE_DIR=./models/hf_cache

# Database (update with your settings)
DATABASE_URL=postgresql://user:password@localhost:5432/ovacare_db

# Application
ENVIRONMENT=production
USE_HF_MODELS=true
TORCH_DEVICE=cuda
"""
    
    env_file = Path(".env")
    if env_file.exists():
        print(f"⚠ .env already exists")
        overwrite = prompt("Overwrite? (yes/no)", "no")
        if overwrite.lower() != "yes":
            print("Skipped creating .env")
        else:
            env_file.write_text(env_content)
            print("✓ Created .env")
    else:
        env_file.write_text(env_content)
        print("✓ Created .env")
    
    # Step 5: Ready to deploy
    print_step(5, "Ready to Deploy")
    
    print("\nNext steps:")
    print("1. Run: python deploy_to_huggingface.py")
    print("2. Models will be uploaded to Hugging Face")
    print("3. Then update your API services to use HF models")
    print("\nFor detailed instructions, see: HF_DEPLOYMENT_GUIDE.md\n")
    
    ready = prompt("Deploy models now? (yes/no)", "yes")
    if ready.lower() == "yes":
        print("\n🚀 Starting deployment...")
        os.system("python deploy_to_huggingface.py")
    else:
        print("\n✓ Setup complete. Run 'python deploy_to_huggingface.py' when ready.")
    
    print_header("✓ Setup Complete!")
    print(f"""
Your Hugging Face models will be available at:
https://huggingface.co/{hf_org}

Next steps to integrate with your API:
1. Update service files to use hf_model_loader
   - acne_service.py
   - image_service.py
   - tabular_service.py
   - treatment_service.py

2. Test the integration:
   python test_hf_loading.py

3. Start your API:
   python -m uvicorn app.main:app --reload
    """)
    
    return 0

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n✗ Setup cancelled")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
