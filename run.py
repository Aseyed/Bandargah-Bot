#!/usr/bin/env python3
"""
Main entry point for the Telegram Download Bot
"""

import asyncio
import sys
import logging
from pathlib import Path

# Add current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from bot import main
from config import settings

def check_setup():
    """Check if the bot is properly set up"""
    issues = []
    
    # Check if .env file exists
    if not Path('.env').exists():
        issues.append("❌ .env file not found. Please copy env_example.txt to .env and configure it.")
    
    # Check if bot token is configured
    if not settings.TELEGRAM_BOT_TOKEN or settings.TELEGRAM_BOT_TOKEN == "your_telegram_bot_token_here":
        issues.append("❌ TELEGRAM_BOT_TOKEN not configured in .env file")
    
    # Check if admin is configured (optional)
    if not settings.ADMIN_TELEGRAM_ID:
        issues.append("⚠️ ADMIN_TELEGRAM_ID not configured (optional for admin features)")
    
    # Check if required directories exist
    required_dirs = ['downloads', 'logs', 'receipts']
    for directory in required_dirs:
        if not Path(directory).exists():
            issues.append(f"❌ Directory '{directory}' not found. Please run setup.py first.")
    
    # Check FFmpeg
    try:
        import subprocess
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        issues.append("❌ FFmpeg not found. Please install FFmpeg and ensure it's in your PATH.")
    
    return issues

def main_wrapper():
    """Main wrapper function with setup checks"""
    print("🤖 BandargahBot")
    print("=" * 40)
    
    # Check setup
    issues = check_setup()
    
    if issues:
        print("⚠️ Setup issues detected:")
        for issue in issues:
            print(f"  {issue}")
        print()
        print("Please fix these issues before running the bot.")
        print("Run 'python setup.py' for automated setup.")
        sys.exit(1)
    
    print("✅ Setup check passed")
    print("🚀 Starting bot...")
    print()
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run the bot
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user")
    except Exception as e:
        print(f"\n❌ Bot crashed: {e}")
        logging.error(f"Bot crashed: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main_wrapper()
