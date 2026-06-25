#!/usr/bin/env python3
"""
CertFlow AI Setup Script
Automated setup for development environment
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(cmd, cwd=None):
    """Run shell command and handle errors"""
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, check=True, capture_output=True, text=True)
        print(f"✅ {cmd}")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running: {cmd}")
        print(f"Error: {e.stderr}")
        return None

def setup_backend():
    """Setup Python backend"""
    print("\n🔧 Setting up Backend (FastAPI + Python)...")
    
    backend_dir = Path("backend")
    
    # Create virtual environment
    print("Creating Python virtual environment...")
    run_command("python -m venv venv", cwd=backend_dir)
    
    # Activate and install dependencies
    if os.name == 'nt':  # Windows
        pip_cmd = "venv\\Scripts\\pip"
    else:  # Unix/Linux/Mac
        pip_cmd = "venv/bin/pip"
    
    print("Installing Python dependencies...")
    run_command(f"{pip_cmd} install --upgrade pip", cwd=backend_dir)
    run_command(f"{pip_cmd} install -r requirements.txt", cwd=backend_dir)
    
    print("✅ Backend setup complete!")

def setup_frontend():
    """Setup React frontend"""
    print("\n🔧 Setting up Frontend (React + Vite)...")
    
    frontend_dir = Path("frontend")
    
    # Install Node.js dependencies
    print("Installing Node.js dependencies...")
    run_command("npm install", cwd=frontend_dir)
    
    print("✅ Frontend setup complete!")

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    dirs = [
        "backend/uploads/templates",
        "backend/uploads/certificates",
        "backend/logs"
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"Created: {dir_path}")

def show_next_steps():
    """Show next steps to user"""
    print("\n" + "="*60)
    print("🎉 CertFlow AI Setup Complete!")
    print("="*60)
    print("\n📋 NEXT STEPS:")
    print("\n1. Configure MongoDB:")
    print("   - Edit backend/.env")
    print("   - Replace <db_username> and <db_password> with your MongoDB Atlas credentials")
    print("\n2. Start the Backend:")
    print("   cd backend")
    if os.name == 'nt':
        print("   venv\\Scripts\\activate")
    else:
        print("   source venv/bin/activate")
    print("   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    print("\n3. Start the Frontend (in new terminal):")
    print("   cd frontend")
    print("   npm run dev")
    print("\n4. Access the application:")
    print("   🌐 Frontend: http://localhost:5173")
    print("   🔧 Backend API: http://localhost:8000")
    print("   📚 API Docs: http://localhost:8000/docs")
    print("\n5. Create your first admin account:")
    print("   - Go to http://localhost:5173/admin/login")
    print("   - Register a new admin account")
    print("\n" + "="*60)

def main():
    """Main setup function"""
    print("🚀 CertFlow AI - Production SaaS Setup")
    print("Generate. Verify. Deliver.")
    print("-" * 40)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        sys.exit(1)
    
    # Check if Node.js is available
    if not run_command("node --version"):
        print("❌ Node.js is required. Please install Node.js 16+")
        sys.exit(1)
    
    # Run setup steps
    create_directories()
    setup_backend()
    setup_frontend()
    show_next_steps()

if __name__ == "__main__":
    main()