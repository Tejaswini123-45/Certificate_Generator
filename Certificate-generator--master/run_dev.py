#!/usr/bin/env python3
"""
CertFlow AI Development Server Runner
Starts both backend and frontend in development mode
"""

import subprocess
import sys
import os
import time
import signal
from pathlib import Path

class DevServer:
    def __init__(self):
        self.processes = []
    
    def start_backend(self):
        """Start FastAPI backend"""
        print("🔧 Starting Backend (FastAPI)...")
        
        backend_dir = Path("backend")
        
        if os.name == 'nt':  # Windows
            python_cmd = "venv\\Scripts\\python"
        else:  # Unix/Linux/Mac
            python_cmd = "venv/bin/python"
        
        cmd = [python_cmd, "-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"]
        
        try:
            process = subprocess.Popen(cmd, cwd=backend_dir)
            self.processes.append(("Backend", process))
            print("✅ Backend started on http://localhost:8000")
            return process
        except Exception as e:
            print(f"❌ Failed to start backend: {e}")
            return None
    
    def start_frontend(self):
        """Start React frontend"""
        print("🌐 Starting Frontend (React + Vite)...")
        
        frontend_dir = Path("frontend")
        cmd = ["npm", "run", "dev"]
        
        try:
            process = subprocess.Popen(cmd, cwd=frontend_dir)
            self.processes.append(("Frontend", process))
            print("✅ Frontend started on http://localhost:5173")
            return process
        except Exception as e:
            print(f"❌ Failed to start frontend: {e}")
            return None
    
    def cleanup(self):
        """Cleanup processes"""
        print("\n🛑 Shutting down servers...")
        for name, process in self.processes:
            try:
                process.terminate()
                process.wait(timeout=5)
                print(f"✅ {name} stopped")
            except subprocess.TimeoutExpired:
                process.kill()
                print(f"🔥 {name} force killed")
            except Exception as e:
                print(f"❌ Error stopping {name}: {e}")
    
    def run(self):
        """Run development servers"""
        print("🚀 CertFlow AI - Development Mode")
        print("=" * 40)
        
        # Check if setup was run
        if not Path("backend/venv").exists():
            print("❌ Backend not set up. Run: python setup.py")
            sys.exit(1)
        
        if not Path("frontend/node_modules").exists():
            print("❌ Frontend not set up. Run: python setup.py")
            sys.exit(1)
        
        try:
            # Start servers
            backend = self.start_backend()
            if not backend:
                sys.exit(1)
            
            time.sleep(2)  # Give backend time to start
            
            frontend = self.start_frontend()
            if not frontend:
                self.cleanup()
                sys.exit(1)
            
            print("\n" + "=" * 50)
            print("🎉 CertFlow AI is running!")
            print("=" * 50)
            print("🌐 Frontend: http://localhost:5173")
            print("🔧 Backend:  http://localhost:8000")
            print("📚 API Docs: http://localhost:8000/docs")
            print("\nPress Ctrl+C to stop all servers")
            print("=" * 50)
            
            # Wait for interrupt
            try:
                while True:
                    time.sleep(1)
                    # Check if processes are still running
                    for name, process in self.processes:
                        if process.poll() is not None:
                            print(f"❌ {name} stopped unexpectedly")
                            raise KeyboardInterrupt
            except KeyboardInterrupt:
                pass
        
        finally:
            self.cleanup()

def main():
    server = DevServer()
    
    # Handle Ctrl+C gracefully
    def signal_handler(sig, frame):
        server.cleanup()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    server.run()

if __name__ == "__main__":
    main()