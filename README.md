# BandargahBot

A powerful Python-based Telegram chatbot that can download videos and audio from multiple platforms including YouTube, Spotify, TikTok, and Instagram.

> **Note**: This project was developed with the help of AI to ensure professional code quality and comprehensive feature implementation.

## Features

- 🎵 **Multi-platform Support**: YouTube, Spotify, TikTok, Instagram
- 🎬 **Video & Audio Downloads**: Supports both video and audio content
- 📱 **Telegram Integration**: Easy-to-use Telegram bot interface
- 🌐 **Multi-language Support**: Persian (Farsi) and English
- 💳 **Payment System**: Trial downloads + paid downloads with receipt verification
- 🔒 **Rate Limiting**: Prevents abuse with configurable rate limits
- 📊 **Database Tracking**: SQLite/PostgreSQL support for user and download tracking
- 🛡️ **Error Handling**: Comprehensive error handling and logging
- ⚡ **Asynchronous Processing**: Fast, non-blocking downloads
- 🔧 **Modular Design**: Easy to extend with new platforms
- 👨‍💼 **Admin Panel**: Payment approval and user management

## Supported Platforms

| Platform | Video | Audio | Notes |
|----------|-------|-------|-------|
| YouTube | ✅ | ✅ | Full support |
| Spotify | ❌ | ✅ | Audio only, requires API keys |
| TikTok | ✅ | ❌ | Video only |
| Instagram | ✅ | ❌ | Video only |

## Installation

### Prerequisites

- Python 3.8 or higher
- FFmpeg (for audio conversion)
- Telegram Bot Token

### 1. Clone the Repository

```bash
git clone <repository-url>
cd bandargah-bot
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Install FFmpeg

**Windows:**
```bash
# Using chocolatey
choco install ffmpeg

# Or download from https://ffmpeg.org/download.html
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt update
sudo apt install ffmpeg
```

### 4. Configure Environment

1. Copy the example environment file:
```bash
cp env_example.txt .env
```

2. Edit `.env` with your configuration:
```env
# Required
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# Optional - for Spotify support
SPOTIFY_CLIENT_ID=your_spotify_client_id
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret

# Optional - for PostgreSQL
DATABASE_URL=postgresql://user:password@localhost/dbname
```

### 5. Create Required Directories

```bash
mkdir downloads
mkdir logs
```

## Usage

### Starting the Bot

```bash
python bot.py
```

### Bot Commands

- `/start` - Welcome message and bot information
- `/help` - Detailed help and usage instructions
- `/status` - Check your recent downloads
- `/platforms` - List supported platforms
- `/settings` - Change language and view account info

### Payment System

- **Trial Downloads**: 3 free downloads for new users
- **Paid Downloads**: 20 additional downloads for $5
- **Payment Method**: Card payment with receipt verification
- **Admin Approval**: Manual approval of payment receipts

### User Interface Features

- **Emoji-Rich Interface**: User-friendly emojis throughout the bot
- **Multi-language Support**: English and Persian with proper RTL support
- **Interactive Buttons**: Easy navigation with inline keyboards
- **Real-time Status**: Clear feedback on download progress and account status

### Using the Bot

1. Start a conversation with your bot on Telegram
2. Send a URL from any supported platform
3. The bot will automatically detect the platform and download the content
4. Receive the downloaded file

### Example Usage

```
User: https://www.youtube.com/watch?v=dQw4w9WgXcQ
Bot: 🔄 Processing your request... This may take a few moments.
Bot: ✅ Download completed successfully!
Bot: [Sends the video file]
```

## Configuration

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `TELEGRAM_BOT_TOKEN` | Your Telegram bot token | - | ✅ |
| `DATABASE_URL` | Database connection string | `sqlite:///./download_bot.db` | ❌ |
| `DOWNLOAD_PATH` | Directory for downloads | `./downloads` | ❌ |
| `MAX_FILE_SIZE` | Maximum file size in bytes | `104857600` (100MB) | ❌ |
| `SPOTIFY_CLIENT_ID` | Spotify API client ID | - | ❌ |
| `SPOTIFY_CLIENT_SECRET` | Spotify API client secret | - | ❌ |
| `MAX_DOWNLOADS_PER_USER` | Rate limit per user | `10` | ❌ |
| `RATE_LIMIT_WINDOW` | Rate limit window in seconds | `3600` (1 hour) | ❌ |
| `LOG_LEVEL` | Logging level | `INFO` | ❌ |

### Database Configuration

The bot supports both SQLite (default) and PostgreSQL:

**SQLite (Default):**
```env
DATABASE_URL=sqlite:///./download_bot.db
```

**PostgreSQL:**
```env
DATABASE_URL=postgresql://username:password@localhost:5432/database_name
```

## Platform-Specific Setup

### Spotify Setup

1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create a new app
3. Get your Client ID and Client Secret
4. Add them to your `.env` file

### Telegram Bot Setup

1. Message [@BotFather](https://t.me/botfather) on Telegram
2. Create a new bot with `/newbot`
3. Get your bot token
4. Add it to your `.env` file

## Architecture

### Project Structure

```
telegram-download-bot/
├── bot.py                 # Main bot application
├── config.py             # Configuration management
├── database.py           # Database models and connection
├── requirements.txt      # Python dependencies
├── env_example.txt       # Environment variables example
├── downloaders/          # Platform-specific downloaders
│   ├── __init__.py
│   ├── base.py          # Base downloader class
│   ├── youtube.py       # YouTube downloader
│   ├── spotify.py       # Spotify downloader
│   ├── tiktok.py        # TikTok downloader
│   ├── instagram.py     # Instagram downloader
│   └── manager.py       # Download manager
├── utils/               # Utility modules
│   ├── __init__.py
│   ├── rate_limiter.py  # Rate limiting logic
│   └── logger.py        # Logging configuration
├── downloads/           # Downloaded files (created automatically)
├── logs/               # Log files (created automatically)
└── README.md           # This file
```

### Key Components

1. **Bot Application** (`bot.py`): Main Telegram bot with command handlers
2. **Download Manager** (`downloaders/manager.py`): Routes requests to appropriate downloaders
3. **Platform Downloaders**: Handle specific platform downloads
4. **Database Layer** (`database.py`): User and download tracking
5. **Rate Limiter** (`utils/rate_limiter.py`): Prevents abuse
6. **Configuration** (`config.py`): Centralized settings management

## Extending the Bot

### Adding New Platforms

1. Create a new downloader class in `downloaders/`:
```python
from .base import BaseDownloader

class NewPlatformDownloader(BaseDownloader):
    def can_handle(self, url: str) -> bool:
        return 'newplatform.com' in url.lower()
    
    async def download(self, url: str, content_type: str = "video"):
        # Implementation here
        pass
```

2. Add it to the download manager in `downloaders/manager.py`

### Adding New Commands

Add new command handlers in `bot.py`:
```python
async def new_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Command implementation
    pass

# In the run() method:
self.application.add_handler(CommandHandler("newcommand", self.new_command))
```

## Monitoring and Logs

### Log Files

- `logs/bot.log` - General application logs
- `logs/error.log` - Error logs only
- `logs/downloads.log` - Download-specific logs

### Database Monitoring

Check the database for user activity and download statistics:

```python
from database import get_db_session, DownloadRequest, User

db = get_db_session()
# Get download statistics
downloads = db.query(DownloadRequest).all()
users = db.query(User).all()
```

## Troubleshooting

### Common Issues

1. **FFmpeg not found**: Install FFmpeg and ensure it's in your PATH
2. **Database connection errors**: Check your DATABASE_URL configuration
3. **Telegram bot not responding**: Verify your bot token
4. **Download failures**: Check logs for specific error messages

### Debug Mode

Set log level to DEBUG in your `.env` file:
```env
LOG_LEVEL=DEBUG
```

## Security Considerations

- The bot includes rate limiting to prevent abuse
- File size limits prevent large downloads
- Duration limits prevent very long content
- All user data is stored securely in the database
- Downloaded files are automatically cleaned up

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the logs for error messages
3. Create an issue on GitHub

## Changelog

### Version 1.0.0
- Initial release
- Support for YouTube, Spotify, TikTok, Instagram
- Rate limiting and database tracking
- Comprehensive error handling and logging
