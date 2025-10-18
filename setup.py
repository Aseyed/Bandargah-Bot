#!/usr/bin/env python3
"""
Setup script for Telegram Download Bot
"""

import os
import sys
from pathlib import Path

def create_directories():
    """Create necessary directories"""
    directories = ['downloads', 'logs', 'receipts']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"Created directory: {directory}")

def check_ffmpeg():
    """Check if FFmpeg is installed"""
    import subprocess
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        print("FFmpeg is installed")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("FFmpeg is not installed or not in PATH")
        print("Please install FFmpeg:")
        print("  Windows: choco install ffmpeg")
        print("  macOS: brew install ffmpeg")
        print("  Linux: sudo apt install ffmpeg")
        return False

def check_environment():
    """Check environment configuration"""
    env_file = Path('.env')
    if not env_file.exists():
        print(".env file not found")
        print("Please copy env_example.txt to .env and configure it:")
        print("  cp env_example.txt .env")
        return False
    
    print(".env file found")
    return True

def install_dependencies():
    """Install Python dependencies"""
    import subprocess
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], check=True)
        print("Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        return False

def main():
    """Main setup function"""
    print("Setting up BandargahBot...")
    print()
    
    # Create directories
    print("Creating directories...")
    create_directories()
    print()
    
    # Check FFmpeg
    print("Checking FFmpeg...")
    ffmpeg_ok = check_ffmpeg()
    print()
    
    # Check environment
    print("Checking environment...")
    env_ok = check_environment()
    print()
    
    # Install dependencies
    print("Installing dependencies...")
    deps_ok = install_dependencies()
    print()
    
    # Summary
    print("Setup Summary:")
    print(f"  Directories: OK")
    print(f"  FFmpeg: {'OK' if ffmpeg_ok else 'FAILED'}")
    print(f"  Environment: {'OK' if env_ok else 'FAILED'}")
    print(f"  Dependencies: {'OK' if deps_ok else 'FAILED'}")
    print()
    
    if all([ffmpeg_ok, env_ok, deps_ok]):
        print("Setup completed successfully!")
        print()
        print("Next steps:")
        print("1. Configure your .env file with your bot token")
        print("2. Run the bot: python bot.py")
    else:
        print("Setup incomplete. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
