#!/usr/bin/env python3
"""
Deployment script for BandargahBot
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f" {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f" {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f" {description} failed: {e}")
        if e.stdout:
            print(f"STDOUT: {e.stdout}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False

def check_python_version():
    """Check Python version"""
    if sys.version_info < (3, 8):
        print(" Python 3.8 or higher is required")
        return False
    print(f" Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def install_system_dependencies():
    """Install system dependencies"""
    print(" Installing system dependencies...")
    
    # Check if we're on a system that supports package managers
    if os.name == 'nt':  # Windows
        print("Windows detected. Please install FFmpeg manually:")
        print("  choco install ffmpeg")
        print("  or download from https://ffmpeg.org/download.html")
        return True
    elif sys.platform == 'darwin':  # macOS
        return run_command("brew install ffmpeg", "Installing FFmpeg via Homebrew")
    else:  # Linux
        return run_command("sudo apt update && sudo apt install -y ffmpeg", "Installing FFmpeg via apt")

def setup_python_environment():
    """Setup Python environment"""
    print("🐍 Setting up Python environment...")
    
    # Create virtual environment
    if not Path("venv").exists():
        if not run_command(f"{sys.executable} -m venv venv", "Creating virtual environment"):
            return False
    
    # Activate virtual environment and install dependencies
    if os.name == 'nt':  # Windows
        activate_cmd = "venv\\Scripts\\activate"
        pip_cmd = "venv\\Scripts\\pip"
    else:  # Unix-like
        activate_cmd = "source venv/bin/activate"
        pip_cmd = "venv/bin/pip"
    
    commands = [
        f"{pip_cmd} install --upgrade pip",
        f"{pip_cmd} install -r requirements.txt"
    ]
    
    for command in commands:
        if not run_command(command, f"Running: {command}"):
            return False
    
    return True

def create_directories():
    """Create necessary directories"""
    directories = ['downloads', 'logs']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f" Created directory: {directory}")
    return True

def create_systemd_service():
    """Create systemd service file for Linux"""
    if sys.platform != 'linux':
        return True
    
    service_content = f"""[Unit]
Description=Telegram Download Bot
After=network.target

[Service]
Type=simple
User={os.getenv('USER', 'bot')}
WorkingDirectory={Path.cwd()}
ExecStart={Path.cwd()}/venv/bin/python {Path.cwd()}/run.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
"""
    
    service_file = Path("/etc/systemd/system/telegram-download-bot.service")
    
    try:
        with open(service_file, 'w') as f:
            f.write(service_content)
        print(f" Created systemd service: {service_file}")
        print("To enable the service:")
        print("  sudo systemctl daemon-reload")
        print("  sudo systemctl enable telegram-download-bot")
        print("  sudo systemctl start telegram-download-bot")
        return True
    except PermissionError:
        print(" Cannot create systemd service file (permission denied)")
        print("You may need to run with sudo or create the service file manually")
        return True

def main():
    """Main deployment function"""
    print(" Deploying BandargahBot")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    print("\n📁 Creating directories...")
    create_directories()
    
    # Install system dependencies
    print("\n Installing system dependencies...")
    install_system_dependencies()
    
    # Setup Python environment
    print("\n🐍 Setting up Python environment...")
    if not setup_python_environment():
        print(" Python environment setup failed")
        sys.exit(1)
    
    # Create systemd service (Linux only)
    if sys.platform == 'linux':
        print("\n Creating systemd service...")
        create_systemd_service()
    
    print("\n Deployment completed!")
    print("\nNext steps:")
    print("1. Copy env_example.txt to .env and configure it")
    print("2. Run the bot:")
    if os.name == 'nt':  # Windows
        print("   venv\\Scripts\\python run.py")
    else:  # Unix-like
        print("   source venv/bin/activate && python run.py")
    print("\nFor production deployment on Linux:")
    print("  sudo systemctl start telegram-download-bot")

if __name__ == "__main__":
    main()
