import asyncio
import logging
import os
from datetime import datetime
from typing import Dict, Any

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
from telegram.constants import ParseMode

from config import settings
from database import get_db_session, User, DownloadRequest, UserRateLimit, Payment, Admin, create_tables
from downloaders.manager import DownloadManager
from utils.rate_limiter import RateLimiter
from utils.logger import setup_logging
from utils.payment_manager import PaymentManager
from languages.translations import get_translation, get_supported_languages

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Initialize download manager
download_manager = DownloadManager(
    download_path=settings.DOWNLOAD_PATH,
    spotify_client_id=settings.SPOTIFY_CLIENT_ID,
    spotify_client_secret=settings.SPOTIFY_CLIENT_SECRET
)

# Initialize rate limiter
rate_limiter = RateLimiter()

# Initialize payment manager
payment_manager = PaymentManager()


class TelegramDownloadBot:
    """
    Main Telegram bot class for handling download requests.
    
    This bot supports multiple platforms (YouTube, Spotify, TikTok, Instagram)
    with multi-language support and a payment system for premium downloads.
    """
    
    def __init__(self):
        """Initialize the bot with required managers."""
        self.application = None
        self.download_manager = download_manager
        self.rate_limiter = rate_limiter
        self.payment_manager = payment_manager
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /start command.
        
        Shows welcome message, language selection for new users,
        and displays trial/payment information.
        """
        user = update.effective_user
        
        # Register user in database
        await self._register_user(user)
        
        # Get user's language preference
        user_lang = await self._get_user_language(user.id)
        
        # Check if user needs language selection
        if not user_lang:
            await self._show_language_selection(update, context)
            return
        
        # Get user's download status
        download_status = await self.payment_manager.check_user_downloads(user.id)
        
        welcome_message = get_translation(user_lang, 'welcome', name=user.first_name)
        
        # Add trial/payment info
        if download_status['is_trial'] and download_status['trial_remaining'] > 0:
            trial_info = get_translation(user_lang, 'trial_info', remaining=download_status['trial_remaining'])
            welcome_message += f"\n\n{trial_info}"
        elif download_status['total_remaining'] == 0:
            payment_info = payment_manager.get_payment_info()
            trial_exhausted = get_translation(user_lang, 'trial_exhausted', card_number=payment_info['card_number'])
            welcome_message += f"\n\n{trial_exhausted}"
        
        keyboard = [
            [InlineKeyboardButton(get_translation(user_lang, 'btn_platforms'), callback_data="platforms")],
            [InlineKeyboardButton(get_translation(user_lang, 'btn_help'), callback_data="help")],
            [InlineKeyboardButton(get_translation(user_lang, 'btn_settings'), callback_data="settings")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            welcome_message,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        user_lang = await self._get_user_language(update.effective_user.id)
        help_message = get_translation(user_lang, 'help')
        
        await update.message.reply_text(help_message, parse_mode=ParseMode.MARKDOWN)
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command"""
        user_id = update.effective_user.id
        
        # Get user's recent downloads
        db = get_db_session()
        try:
            recent_downloads = db.query(DownloadRequest).filter(
                DownloadRequest.telegram_id == user_id
            ).order_by(DownloadRequest.created_at.desc()).limit(5).all()
            
            if not recent_downloads:
                await update.message.reply_text("No recent downloads found.")
                return
            
            status_message = "**Your Recent Downloads:**\n\n"
            for download in recent_downloads:
                status_emoji = "✅" if download.status == "completed" else "❌" if download.status == "failed" else "⏳"
                status_message += f"{status_emoji} {download.platform.upper()} - {download.status}\n"
                if download.created_at:
                    status_message += f"   📅 {download.created_at.strftime('%Y-%m-%d %H:%M')}\n"
                if download.error_message:
                    status_message += f"   ❌ {download.error_message}\n"
                status_message += "\n"
            
            await update.message.reply_text(status_message, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            logger.error(f"Error getting status: {e}")
            await update.message.reply_text("Error retrieving status. Please try again.")
        finally:
            db.close()
    
    async def platforms_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /platforms command"""
        user_lang = await self._get_user_language(update.effective_user.id)
        platforms_message = get_translation(user_lang, 'platforms')
        
        await update.message.reply_text(platforms_message, parse_mode=ParseMode.MARKDOWN)
    
    async def settings_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /settings command"""
        user = update.effective_user
        user_lang = await self._get_user_language(user.id)
        
        # Get user's download status
        download_status = await self.payment_manager.check_user_downloads(user.id)
        
        # Get language name
        lang_name = "English" if user_lang == 'en' else "فارسی"
        
        settings_message = get_translation(
            user_lang, 
            'settings',
            language=lang_name,
            downloads=download_status['total_remaining'],
            status="Trial" if download_status['is_trial'] else "Paid"
        )
        
        keyboard = [
            [InlineKeyboardButton(get_translation(user_lang, 'btn_language'), callback_data="language")],
            [InlineKeyboardButton(get_translation(user_lang, 'btn_payment'), callback_data="payment")],
            [InlineKeyboardButton(get_translation(user_lang, 'btn_back'), callback_data="back_to_start")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            settings_message,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle incoming messages (URLs).
        
        Processes download requests, checks user quotas,
        and manages the download workflow.
        """
        user = update.effective_user
        message_text = update.message.text
        user_lang = await self._get_user_language(user.id)
        
        # Check if message contains a URL
        if not self._is_url(message_text):
            await update.message.reply_text(
                get_translation(user_lang, 'invalid_url')
            )
            return
        
        # Check if user has downloads remaining
        download_status = await self.payment_manager.check_user_downloads(user.id)
        if not download_status['can_download']:
            payment_info = self.payment_manager.get_payment_info()
            if download_status['trial_remaining'] == 0 and download_status['paid_remaining'] == 0:
                trial_exhausted = get_translation(user_lang, 'trial_exhausted', card_number=payment_info['card_number'])
                await update.message.reply_text(trial_exhausted, parse_mode=ParseMode.MARKDOWN)
            else:
                rate_limit_msg = get_translation(user_lang, 'rate_limit_exceeded')
                await update.message.reply_text(rate_limit_msg)
            return
        
        # Check rate limits
        if not await self.rate_limiter.check_rate_limit(user.id):
            rate_limit_msg = get_translation(user_lang, 'rate_limit_exceeded')
            await update.message.reply_text(rate_limit_msg)
            return
        
        # Register user
        await self._register_user(user)
        
        # Show processing message
        processing_message = await update.message.reply_text(
            get_translation(user_lang, 'processing')
        )
        
        try:
            # Determine content type (default to video)
            content_type = "video"
            if any(keyword in message_text.lower() for keyword in ["audio", "music", "song"]):
                content_type = "audio"
            
            # Create download request record
            db = get_db_session()
            download_request = DownloadRequest(
                user_id=user.id,
                telegram_id=user.id,
                url=message_text,
                platform=self._detect_platform(message_text),
                content_type=content_type,
                status="processing"
            )
            db.add(download_request)
            db.commit()
            request_id = download_request.id
            db.close()
            
            # Download the content
            result = await self.download_manager.download(message_text, content_type)
            
            # Update download request
            db = get_db_session()
            download_request = db.query(DownloadRequest).filter(DownloadRequest.id == request_id).first()
            
            if result.get('success'):
                # Use one download from user's quota
                await self.payment_manager.use_download(user.id)
                
                download_request.status = "completed"
                download_request.file_path = result.get('file_path')
                download_request.file_size = result.get('file_size')
                download_request.completed_at = datetime.utcnow()
                
                # Send the file
                await self._send_file(update, context, result)
                
            else:
                download_request.status = "failed"
                download_request.error_message = result.get('error', 'Unknown error')
                download_request.completed_at = datetime.utcnow()
                
                error_msg = get_translation(user_lang, 'download_failed', error=result.get('error', 'Unknown error'))
                await processing_message.edit_text(error_msg)
            
            db.commit()
            db.close()
            
        except Exception as e:
            logger.error(f"Error processing download: {e}")
            await processing_message.edit_text(
                "❌ An error occurred while processing your request. Please try again."
            )
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle callback queries from inline keyboards"""
        query = update.callback_query
        await query.answer()
        
        user_lang = await self._get_user_language(query.from_user.id)
        
        if query.data == "platforms":
            await self.platforms_command(update, context)
        elif query.data == "help":
            await self.help_command(update, context)
        elif query.data == "settings":
            await self.settings_command(update, context)
        elif query.data == "language":
            await self._show_language_selection(update, context)
        elif query.data == "payment":
            await self._show_payment_info(update, context)
        elif query.data.startswith("lang_"):
            lang_code = query.data.split("_")[1]
            await self._set_user_language(query.from_user.id, lang_code)
            lang_changed = get_translation(user_lang, 'language_changed', language=lang_code.upper())
            await query.edit_message_text(lang_changed)
        elif query.data == "back_to_start":
            await self.start_command(update, context)
        elif query.data == "send_receipt":
            await self._request_receipt(update, context)
    
    async def _register_user(self, user):
        """Register or update user in database"""
        db = get_db_session()
        try:
            existing_user = db.query(User).filter(User.telegram_id == user.id).first()
            
            if existing_user:
                # Update last activity
                existing_user.last_activity = datetime.utcnow()
                existing_user.username = user.username
                existing_user.first_name = user.first_name
                existing_user.last_name = user.last_name
            else:
                # Create new user
                new_user = User(
                    telegram_id=user.id,
                    username=user.username,
                    first_name=user.first_name,
                    last_name=user.last_name
                )
                db.add(new_user)
            
            db.commit()
        except Exception as e:
            logger.error(f"Error registering user: {e}")
        finally:
            db.close()
    
    async def _send_file(self, update: Update, context: ContextTypes.DEFAULT_TYPE, result: Dict[str, Any]):
        """Send downloaded file to user"""
        try:
            file_path = result.get('file_path')
            if not file_path or not os.path.exists(file_path):
                await update.message.reply_text("❌ File not found after download.")
                return
            
            # Check file size
            file_size = os.path.getsize(file_path)
            if file_size > settings.MAX_FILE_SIZE:
                await update.message.reply_text(
                    f"❌ File too large ({file_size / 1024 / 1024:.1f}MB). Max size is {settings.MAX_FILE_SIZE / 1024 / 1024:.1f}MB."
                )
                return
            
            # Send file based on content type
            if result.get('content_type') == 'audio':
                await context.bot.send_audio(
                    chat_id=update.effective_chat.id,
                    audio=open(file_path, 'rb'),
                    title=result.get('title', 'Downloaded Audio'),
                    duration=result.get('duration', 0)
                )
            else:
                await context.bot.send_video(
                    chat_id=update.effective_chat.id,
                    video=open(file_path, 'rb'),
                    caption=f"📹 {result.get('title', 'Downloaded Video')}"
                )
            
            # Clean up file after sending
            try:
                os.remove(file_path)
            except Exception as e:
                logger.error(f"Error cleaning up file: {e}")
                
        except Exception as e:
            logger.error(f"Error sending file: {e}")
            await update.message.reply_text("❌ Error sending file. Please try again.")
    
    def _is_url(self, text: str) -> bool:
        """Check if text is a valid URL"""
        return any(domain in text.lower() for domain in [
            'youtube.com', 'youtu.be', 'spotify.com', 'tiktok.com', 'instagram.com'
        ])
    
    def _detect_platform(self, url: str) -> str:
        """Detect platform from URL"""
        if 'youtube.com' in url or 'youtu.be' in url:
            return 'youtube'
        elif 'spotify.com' in url:
            return 'spotify'
        elif 'tiktok.com' in url:
            return 'tiktok'
        elif 'instagram.com' in url:
            return 'instagram'
        else:
            return 'unknown'
    
    async def _get_user_language(self, telegram_id: int) -> str:
        """Get user's preferred language"""
        db = get_db_session()
        try:
            user = db.query(User).filter(User.telegram_id == telegram_id).first()
            return user.language if user else 'en'
        except Exception as e:
            logger.error(f"Error getting user language: {e}")
            return 'en'
        finally:
            db.close()
    
    async def _set_user_language(self, telegram_id: int, language: str):
        """Set user's preferred language"""
        db = get_db_session()
        try:
            user = db.query(User).filter(User.telegram_id == telegram_id).first()
            if user:
                user.language = language
                db.commit()
        except Exception as e:
            logger.error(f"Error setting user language: {e}")
        finally:
            db.close()
    
    async def _show_language_selection(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show language selection menu"""
        user_lang = await self._get_user_language(update.effective_user.id)
        
        # If user has no language set, show selection
        if not user_lang:
            user_lang = 'en'  # Default to English for the selection menu
        
        message = get_translation(user_lang, 'language_selection')
        
        keyboard = [
            [InlineKeyboardButton("🇺🇸 English", callback_data="lang_en")],
            [InlineKeyboardButton("🇮🇷 فارسی", callback_data="lang_fa")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if update.callback_query:
            await update.callback_query.edit_message_text(
                message,
                reply_markup=reply_markup
            )
        else:
            await update.message.reply_text(
                message,
                reply_markup=reply_markup
            )
    
    async def _show_payment_info(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show payment information"""
        user_lang = await self._get_user_language(update.effective_user.id)
        payment_info = self.payment_manager.get_payment_info()
        
        message = get_translation(
            user_lang, 
            'payment_instructions',
            card_number=payment_info['card_number']
        )
        
        keyboard = [
            [InlineKeyboardButton(get_translation(user_lang, 'btn_send_receipt'), callback_data="send_receipt")],
            [InlineKeyboardButton(get_translation(user_lang, 'btn_back'), callback_data="settings")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if update.callback_query:
            await update.callback_query.edit_message_text(
                message,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )
        else:
            await update.message.reply_text(
                message,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )
    
    async def _request_receipt(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Request payment receipt from user"""
        user_lang = await self._get_user_language(update.effective_user.id)
        
        message = get_translation(user_lang, 'receipt_received')
        
        # Set user state to waiting for receipt
        context.user_data['waiting_for_receipt'] = True
        
        keyboard = [
            [InlineKeyboardButton(get_translation(user_lang, 'btn_cancel'), callback_data="cancel_receipt")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if update.callback_query:
            await update.callback_query.edit_message_text(
                message,
                reply_markup=reply_markup
            )
        else:
            await update.message.reply_text(
                message,
                reply_markup=reply_markup
            )
    
    async def run(self):
        """Run the bot"""
        # Create application
        self.application = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()
        
        # Add handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("status", self.status_command))
        self.application.add_handler(CommandHandler("platforms", self.platforms_command))
        self.application.add_handler(CommandHandler("settings", self.settings_command))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        self.application.add_handler(MessageHandler(filters.PHOTO, self.handle_photo))
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))
        
        # Create database tables
        create_tables()
        
        # Start the bot
        logger.info("Starting Telegram Download Bot...")
        await self.application.run_polling()
    
    async def handle_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle photo messages (receipt submissions)"""
        user = update.effective_user
        user_lang = await self._get_user_language(user.id)
        
        # Check if user is waiting for receipt submission
        if not context.user_data.get('waiting_for_receipt', False):
            await update.message.reply_text(
                get_translation(user_lang, 'invalid_url')
            )
            return
        
        try:
            # Get the photo file
            photo = update.message.photo[-1]  # Get highest resolution
            file = await context.bot.get_file(photo.file_id)
            
            # Save photo locally
            photo_path = f"receipts/receipt_{user.id}_{datetime.utcnow().timestamp()}.jpg"
            os.makedirs("receipts", exist_ok=True)
            await file.download_to_drive(photo_path)
            
            # Submit payment receipt
            result = await self.payment_manager.submit_payment_receipt(
                user.id, 
                photo.file_id, 
                photo_path
            )
            
            if result['success']:
                receipt_received = get_translation(user_lang, 'receipt_received')
                await update.message.reply_text(receipt_received)
                
                # Clear waiting state
                context.user_data['waiting_for_receipt'] = False
            else:
                error_msg = get_translation(user_lang, 'download_failed', error=result.get('error', 'Unknown error'))
                await update.message.reply_text(error_msg)
                
        except Exception as e:
            logger.error(f"Error handling photo: {e}")
            error_msg = get_translation(user_lang, 'download_failed', error='Failed to process receipt')
            await update.message.reply_text(error_msg)


async def main():
    """Main function"""
    bot = TelegramDownloadBot()
    await bot.run()


if __name__ == "__main__":
    asyncio.run(main())
