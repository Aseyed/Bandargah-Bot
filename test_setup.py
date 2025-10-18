#!/usr/bin/env python3
"""
Test script to verify the Telegram Download Bot setup
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import telegram
        print("telegram module imported")
    except ImportError as e:
        print(f"telegram module import failed: {e}")
        return False
    
    try:
        import yt_dlp
        print("yt_dlp module imported")
    except ImportError as e:
        print(f"yt_dlp module import failed: {e}")
        return False
    
    try:
        import sqlalchemy
        print(" sqlalchemy module imported")
    except ImportError as e:
        print(f" sqlalchemy module import failed: {e}")
        return False
    
    try:
        from pydantic_settings import BaseSettings
        print(" pydantic_settings module imported")
    except ImportError as e:
        print(f" pydantic_settings module import failed: {e}")
        return False
    
    return True

def test_config():
    """Test configuration loading"""
    print("\n⚙️ Testing configuration...")
    
    try:
        from config import settings
        print(" Configuration loaded")
        
        # Check if bot token is configured
        if hasattr(settings, 'TELEGRAM_BOT_TOKEN') and settings.TELEGRAM_BOT_TOKEN:
            if settings.TELEGRAM_BOT_TOKEN == "your_telegram_bot_token_here":
                print(" Bot token not configured (using example value)")
            else:
                print(" Bot token configured")
        else:
            print(" Bot token not found in configuration")
            return False
        
        return True
    except Exception as e:
        print(f" Configuration test failed: {e}")
        return False

def test_database():
    """Test database connection"""
    print("\n🗄️ Testing database...")
    
    try:
        from database import create_tables, get_db_session
        print(" Database module imported")
        
        # Test table creation
        create_tables()
        print(" Database tables created")
        
        # Test database session
        db = get_db_session()
        db.close()
        print(" Database connection successful")
        
        return True
    except Exception as e:
        print(f" Database test failed: {e}")
        return False

def test_downloaders():
    """Test downloader modules"""
    print("\n📥 Testing downloaders...")
    
    try:
        from downloaders.manager import DownloadManager
        print(" Download manager imported")
        
        # Test downloader initialization
        dm = DownloadManager()
        print(" Download manager initialized")
        
        # Test platform detection
        platforms = dm.get_supported_platforms()
        print(f" Supported platforms: {', '.join(platforms)}")
        
        return True
    except Exception as e:
        print(f" Downloader test failed: {e}")
        return False

def test_utilities():
    """Test utility modules"""
    print("\n🔧 Testing utilities...")
    
    try:
        from utils.rate_limiter import RateLimiter
        from utils.logger import setup_logging
        print(" Utility modules imported")
        
        # Test rate limiter
        rl = RateLimiter()
        print(" Rate limiter initialized")
        
        # Test logging setup
        setup_logging()
        print(" Logging setup completed")
        
        return True
    except Exception as e:
        print(f" Utility test failed: {e}")
        return False

def test_directories():
    """Test if required directories exist"""
    print("\n📁 Testing directories...")
    
    required_dirs = ['downloads', 'logs']
    for directory in required_dirs:
        if Path(directory).exists():
            print(f" Directory '{directory}' exists")
        else:
            print(f" Directory '{directory}' not found")
            return False
    
    return True

def test_ffmpeg():
    """Test if FFmpeg is available"""
    print("\n🎬 Testing FFmpeg...")
    
    try:
        import subprocess
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        print(" FFmpeg is available")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(" FFmpeg not found or not working")
        print("Please install FFmpeg:")
        print("  Windows: choco install ffmpeg")
        print("  macOS: brew install ffmpeg")
        print("  Linux: sudo apt install ffmpeg")
        return False

def main():
    """Main test function"""
    print(" Telegram Download Bot Setup Test")
    print("=" * 40)
    
    tests = [
        ("Imports", test_imports),
        ("Configuration", test_config),
        ("Database", test_database),
        ("Downloaders", test_downloaders),
        ("Utilities", test_utilities),
        ("Directories", test_directories),
        ("FFmpeg", test_ffmpeg),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f" {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n📊 Test Summary:")
    print("=" * 20)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = " PASS" if result else " FAIL"
        print(f"{test_name:15} {status}")
        if result:
            passed += 1
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print(" All tests passed! The bot is ready to run.")
        print("\nNext steps:")
        print("1. Configure your .env file with your bot token")
        print("2. Run the bot: python run.py")
    else:
        print(" Some tests failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
