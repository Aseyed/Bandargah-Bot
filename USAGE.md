# BandargahBot - Usage Guide

## Quick Start

### 1. Setup

```bash
# Clone the repository
git clone <repository-url>
cd bandargah-bot

# Run setup script
python setup.py

# Configure environment
cp env_example.txt .env
# Edit .env with your bot token
```

### 2. Run the Bot

```bash
# Test the setup
python test_setup.py

# Run the bot
python run.py
```

## Bot Commands

### Basic Commands

- `/start` - Welcome message and bot information
- `/help` - Detailed help and usage instructions
- `/status` - Check your recent downloads
- `/platforms` - List supported platforms

### Using the Bot

1. **Start a conversation** with your bot on Telegram
2. **Send a URL** from any supported platform
3. **Wait for processing** - The bot will download the content
4. **Receive the file** - The bot will send it back to you

## Supported Platforms

### YouTube
- **Videos**: Full support for video downloads (up to 720p)
- **Audio**: MP3 conversion with 192kbps quality
- **Example URLs**:
  - `https://www.youtube.com/watch?v=dQw4w9WgXcQ`
  - `https://youtu.be/dQw4w9WgXcQ`

### Spotify
- **Audio only**: Downloads as MP3 files
- **Requires**: Spotify API credentials (optional)
- **Example URLs**:
  - `https://open.spotify.com/track/4iV5W9uYEdYUVa79Axb7Rh`

### TikTok
- **Videos**: Full support for video downloads
- **Example URLs**:
  - `https://www.tiktok.com/@username/video/1234567890`

### Instagram
- **Videos**: Full support for video downloads
- **Example URLs**:
  - `https://www.instagram.com/p/ABC123/`

## Usage Examples

### Example 1: Download YouTube Video
```
User: https://www.youtube.com/watch?v=dQw4w9WgXcQ
Bot: 🔄 Processing your request... This may take a few moments.
Bot: ✅ Download completed successfully!
Bot: [Sends the video file]
```

### Example 2: Download YouTube Audio
```
User: https://www.youtube.com/watch?v=dQw4w9WgXcQ audio
Bot: 🔄 Processing your request... This may take a few moments.
Bot: ✅ Download completed successfully!
Bot: [Sends the audio file]
```

### Example 3: Download Spotify Track
```
User: https://open.spotify.com/track/4iV5W9uYEdYUVa79Axb7Rh
Bot: 🔄 Processing your request... This may take a few moments.
Bot: ✅ Download completed successfully!
Bot: [Sends the audio file]
```

### Example 4: Trial System
```
User: /start
Bot: 🎵 Welcome to BandargahBot! 🎵
Bot: 🎁 Free Trial Available!
Bot: You have 3 free downloads remaining.

User: [Downloads content]
Bot: ✅ Download completed successfully!
Bot: You have 2 free downloads remaining.
```

### Example 5: Payment Process
```
User: [After exhausting trial]
Bot: ❌ Free downloads exhausted!
Bot: 💳 Payment Instructions:
Bot: 1. Send $5 to card number: 1234-5678-9012-3456
Bot: 2. Take a clear photo of the receipt
Bot: 3. Send the receipt photo to this bot

User: [Sends receipt photo]
Bot: 📸 Receipt received!
Bot: Your payment receipt has been submitted for verification.
```

## Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Required
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# Optional - Database
DATABASE_URL=sqlite:///./download_bot.db

# Optional - Download settings
DOWNLOAD_PATH=./downloads
MAX_FILE_SIZE=104857600

# Optional - Spotify API
SPOTIFY_CLIENT_ID=your_spotify_client_id
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret

# Optional - Rate limiting
MAX_DOWNLOADS_PER_USER=10
RATE_LIMIT_WINDOW=3600

# Optional - Logging
LOG_LEVEL=INFO
```

### Getting a Telegram Bot Token

1. Message [@BotFather](https://t.me/botfather) on Telegram
2. Send `/newbot` command
3. Follow the instructions to create your bot
4. Copy the bot token to your `.env` file

### Getting Spotify API Credentials (Optional)

1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create a new app
3. Get your Client ID and Client Secret
4. Add them to your `.env` file

## Deployment Options

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the bot
python run.py
```

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# Or build manually
docker build -t telegram-download-bot .
docker run -d --name telegram-bot --env-file .env telegram-download-bot
```

### Production Deployment

#### Using systemd (Linux)

```bash
# Run deployment script
python deploy.py

# Enable and start service
sudo systemctl enable telegram-download-bot
sudo systemctl start telegram-download-bot
```

#### Using Docker

```bash
# Production Docker setup
docker-compose -f docker-compose.yml up -d
```

## Monitoring and Maintenance

### Log Files

- `logs/bot.log` - General application logs
- `logs/error.log` - Error logs only
- `logs/downloads.log` - Download-specific logs

### Database Management

The bot uses SQLite by default. For production, consider PostgreSQL:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/telegram_bot
```

### File Cleanup

Downloaded files are automatically cleaned up after sending. You can also manually clean old files:

```bash
# Clean files older than 24 hours
find downloads/ -type f -mtime +1 -delete
```

## Troubleshooting

### Common Issues

1. **Bot not responding**
   - Check if the bot token is correct
   - Verify the bot is running
   - Check logs for errors

2. **Download failures**
   - Check if FFmpeg is installed
   - Verify the URL is from a supported platform
   - Check file size limits

3. **Database errors**
   - Check database connection string
   - Ensure database permissions
   - Check disk space

### Debug Mode

Enable debug logging:

```env
LOG_LEVEL=DEBUG
```

### Testing

Run the test suite:

```bash
python test_setup.py
```

## Rate Limiting

The bot includes built-in rate limiting:

- **Default**: 10 downloads per hour per user
- **Configurable**: Set `MAX_DOWNLOADS_PER_USER` and `RATE_LIMIT_WINDOW`
- **Automatic**: Resets every hour

## Security Features

- **File size limits**: Prevents large downloads
- **Duration limits**: Prevents very long content
- **Rate limiting**: Prevents abuse
- **Input validation**: Validates URLs and content types
- **Error handling**: Graceful error handling

## Performance Tips

1. **Use SSD storage** for faster file operations
2. **Monitor disk space** for download directory
3. **Set appropriate rate limits** based on your server capacity
4. **Use PostgreSQL** for better performance with many users
5. **Regular cleanup** of old files and logs

## Support

For issues and questions:

1. Check the troubleshooting section
2. Review the logs for error messages
3. Test with the provided test script
4. Create an issue on GitHub

## Advanced Usage

### Custom Downloaders

You can add custom downloaders by:

1. Creating a new class in `downloaders/`
2. Inheriting from `BaseDownloader`
3. Implementing required methods
4. Adding to the download manager

### Webhook Mode

For production deployments, consider using webhooks instead of polling:

```python
# In bot.py, replace run_polling() with:
await application.run_webhook(
    listen="0.0.0.0",
    port=8443,
    webhook_url="https://yourdomain.com/webhook"
)
```

### Database Migrations

For schema changes, use Alembic:

```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migration
alembic upgrade head
```
