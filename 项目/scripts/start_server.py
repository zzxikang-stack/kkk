import subprocess
import sys
import os

def start_server():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    print("Initializing database...")
    subprocess.run([sys.executable, "scripts/init_db.py"], check=True)
    
    print("\nStarting FastAPI server...")
    subprocess.run([
        sys.executable, "-m", "uvicorn",
        "main:app",
        "--host", "0.0.0.0",
        "--port", "8000",
        "--reload"
    ], check=True)

if __name__ == "__main__":
    start_server()
