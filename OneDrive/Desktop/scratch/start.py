#!/usr/bin/env python3
"""
Quick Start Script for OvaCare Deployment
This script helps you get started with the Hugging Face deployment
"""

import os
import sys
import subprocess
from pathlib import Path

def print_header(text):
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")

def run_command(cmd, description):
    """Run a shell command"""
    print(f"📍 {description}")
    print(f"   Running: {' '.join(cmd)}\n")
    result = subprocess.run(cmd, cwd=str(Path(__file__).parent))
    return result.returncode == 0

def main():
    print_header("🚀 OvaCare - Quick Start Guide")
    
    options = [
        "1. Setup Hugging Face (Create .env & credentials)",
        "2. Deploy Models (Upload to Hugging Face)",
        "3. Test Integration (Verify everything works)",
        "4. Start API (Run local development server)",
        "5. Docker (Build & run with Docker)",
        "6. Full Deployment (Do all steps 1-4)",
        "0. Exit"
    ]
    
    while True:
        print("\nChoose an option:")
        for option in options:
            print(f"  {option}")
        
        choice = input("\nEnter choice (0-6): ").strip()
        
        if choice == "0":
            print("\n✓ Goodbye!")
            break
        
        elif choice == "1":
            print_header("Step 1: Setup Hugging Face")
            print("This will create .env file with your HF credentials")
            if run_command([sys.executable, "setup_huggingface.py"], "Running setup wizard"):
                print("\n✓ Setup complete!")
            else:
                print("\n✗ Setup failed")
        
        elif choice == "2":
            print_header("Step 2: Deploy Models to Hugging Face")
            print("This will upload all 4 models to your HF organization")
            if run_command([sys.executable, "deploy_to_huggingface.py"], "Deploying models"):
                print("\n✓ Models deployed!")
            else:
                print("\n✗ Deployment failed")
        
        elif choice == "3":
            print_header("Step 3: Test Integration")
            print("Testing that HF models can be loaded correctly")
            if run_command([sys.executable, "test_hf_loading.py"], "Running tests"):
                print("\n✓ All tests passed!")
            else:
                print("\n✗ Tests failed")
        
        elif choice == "4":
            print_header("Step 4: Start API")
            print("Starting FastAPI development server on http://localhost:8000")
            print("\nPress Ctrl+C to stop")
            print("-" * 70 + "\n")
            
            # Change to backend directory and run uvicorn
            os.chdir(Path(__file__).parent / "backend")
            try:
                subprocess.run([
                    sys.executable, "-m", "uvicorn",
                    "app.main:app",
                    "--reload",
                    "--host", "0.0.0.0",
                    "--port", "8000"
                ])
            except KeyboardInterrupt:
                print("\n✓ API stopped")
        
        elif choice == "5":
            print_header("Step 5: Docker")
            print("Building and running with Docker")
            
            docker_options = [
                "1. Build Docker image",
                "2. Run with docker-compose (full stack)",
                "3. View running containers",
                "4. Stop containers",
                "0. Back"
            ]
            
            while True:
                print("\nDocker options:")
                for opt in docker_options:
                    print(f"  {opt}")
                
                docker_choice = input("\nEnter choice (0-4): ").strip()
                
                if docker_choice == "0":
                    break
                elif docker_choice == "1":
                    if run_command(["docker", "build", "-t", "ovacare-api:latest", "."], "Building Docker image"):
                        print("\n✓ Image built successfully!")
                    else:
                        print("\n✗ Build failed")
                elif docker_choice == "2":
                    if run_command(["docker-compose", "up", "-d"], "Starting docker-compose"):
                        print("\n✓ Containers started!")
                        print("  API: http://localhost:8000")
                        print("  Database: localhost:5432")
                        print("  Redis: localhost:6379")
                    else:
                        print("\n✗ docker-compose failed")
                elif docker_choice == "3":
                    run_command(["docker", "ps"], "Listing containers")
                elif docker_choice == "4":
                    if run_command(["docker-compose", "down"], "Stopping containers"):
                        print("\n✓ Containers stopped")
                    else:
                        print("\n✗ Stop failed")
        
        elif choice == "6":
            print_header("Full Deployment (Steps 1-4)")
            steps = [
                (1, "Setup", [sys.executable, "setup_huggingface.py"]),
                (2, "Deploy Models", [sys.executable, "deploy_to_huggingface.py"]),
                (3, "Test", [sys.executable, "test_hf_loading.py"]),
            ]
            
            for step_num, desc, cmd in steps:
                print_header(f"Step {step_num}: {desc}")
                if not run_command(cmd, desc):
                    print(f"\n✗ {desc} failed - stopping")
                    break
            
            print_header("✓ Deployment Complete!")
            print("Next steps:")
            print("1. Update 4 service files (see INTEGRATION_GUIDE.md)")
            print("2. Run: python app.py")
            print("3. Test endpoints at http://localhost:8000/docs")
        
        else:
            print("\n✗ Invalid choice")
    
    print("\n✓ Goodbye!\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✗ Interrupted")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
