#!/usr/bin/env python3
"""
Admin panel for Telegram Download Bot
Handles payment approvals and user management
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, Any

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.constants import ParseMode

from config import settings
from database import get_db_session, Payment, Admin, User
from utils.payment_manager import PaymentManager
from languages.translations import get_translation

logger = logging.getLogger(__name__)

# Initialize payment manager
payment_manager = PaymentManager()


class AdminPanel:
    """Admin panel for managing payments and users"""
    
    def __init__(self):
        self.application = None
        self.payment_manager = payment_manager
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command for admin"""
        user = update.effective_user
        
        # Check if user is admin
        if not await self._is_admin(user.id):
            await update.message.reply_text("Access denied. You are not an admin.")
            return
        
        # Get pending payments
        pending_payments = await self.payment_manager.get_pending_payments()
        
        message = f"🔧 **Admin Panel**\n\n"
        message += f"📊 **Statistics:**\n"
        message += f"• Pending payments: {len(pending_payments)}\n"
        message += f"• Total users: {await self._get_total_users()}\n\n"
        message += f"**Commands:**\n"
        message += f"/payments - View pending payments\n"
        message += f"/users - View user statistics\n"
        message += f"/addadmin <user_id> - Add new admin\n"
        
        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)
    
    async def payments_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /payments command"""
        if not await self._is_admin(update.effective_user.id):
            await update.message.reply_text("Access denied.")
            return
        
        pending_payments = await self.payment_manager.get_pending_payments()
        
        if not pending_payments:
            await update.message.reply_text("No pending payments.")
            return
        
        for payment in pending_payments:
            await self._show_payment_details(update, context, payment)
    
    async def users_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /users command"""
        if not await self._is_admin(update.effective_user.id):
            await update.message.reply_text("Access denied.")
            return
        
        # Get user statistics
        db = get_db_session()
        try:
            total_users = db.query(User).count()
            active_users = db.query(User).filter(User.is_active == True).count()
            trial_users = db.query(User).filter(User.trial_downloads_used > 0).count()
            paid_users = db.query(User).filter(User.paid_downloads_remaining > 0).count()
            
            message = f"📊 **User Statistics**\n\n"
            message += f"• Total users: {total_users}\n"
            message += f"• Active users: {active_users}\n"
            message += f"• Trial users: {trial_users}\n"
            message += f"• Paid users: {paid_users}\n"
            
            await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            logger.error(f"Error getting user statistics: {e}")
            await update.message.reply_text("Error retrieving statistics.")
        finally:
            db.close()
    
    async def addadmin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /addadmin command"""
        if not await self._is_admin(update.effective_user.id):
            await update.message.reply_text("Access denied.")
            return
        
        if not context.args:
            await update.message.reply_text("Usage: /addadmin <user_id>")
            return
        
        try:
            user_id = int(context.args[0])
            await self._add_admin(user_id)
            await update.message.reply_text(f"Admin added: {user_id}")
        except ValueError:
            await update.message.reply_text("Invalid user ID.")
        except Exception as e:
            logger.error(f"Error adding admin: {e}")
            await update.message.reply_text("Error adding admin.")
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle callback queries"""
        query = update.callback_query
        await query.answer()
        
        if not await self._is_admin(query.from_user.id):
            await query.edit_message_text("Access denied.")
            return
        
        if query.data.startswith("approve_"):
            payment_id = int(query.data.split("_")[1])
            await self._approve_payment(update, context, payment_id)
        elif query.data.startswith("reject_"):
            payment_id = int(query.data.split("_")[1])
            await self._reject_payment(update, context, payment_id)
        elif query.data == "back_to_payments":
            await self.payments_command(update, context)
    
    async def _show_payment_details(self, update: Update, context: ContextTypes.DEFAULT_TYPE, payment: Dict[str, Any]):
        """Show payment details to admin"""
        db = get_db_session()
        try:
            user = db.query(User).filter(User.telegram_id == payment['user_telegram_id']).first()
            
            message = f"💳 **Payment Details**\n\n"
            message += f"**User:** {user.first_name if user else 'Unknown'} (@{user.username if user else 'N/A'})\n"
            message += f"**User ID:** {payment['user_telegram_id']}\n"
            message += f"**Amount:** ${payment['amount'] / 100:.2f}\n"
            message += f"**Date:** {payment['created_at'].strftime('%Y-%m-%d %H:%M')}\n"
            message += f"**Payment ID:** {payment['id']}\n"
            
            keyboard = [
                [
                    InlineKeyboardButton("✅ Approve", callback_data=f"approve_{payment['id']}"),
                    InlineKeyboardButton("❌ Reject", callback_data=f"reject_{payment['id']}")
                ],
                [InlineKeyboardButton("🔙 Back", callback_data="back_to_payments")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            # Send photo if available
            if payment['receipt_photo_id']:
                await update.message.reply_photo(
                    photo=payment['receipt_photo_id'],
                    caption=message,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
            else:
                await update.message.reply_text(
                    message,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
                
        except Exception as e:
            logger.error(f"Error showing payment details: {e}")
            await update.message.reply_text("Error retrieving payment details.")
        finally:
            db.close()
    
    async def _approve_payment(self, update: Update, context: ContextTypes.DEFAULT_TYPE, payment_id: int):
        """Approve a payment"""
        try:
            result = await self.payment_manager.approve_payment(payment_id, update.effective_user.id)
            
            if result['success']:
                await update.callback_query.edit_message_text(
                    f"Payment approved!\n\n"
                    f"User {result['user_telegram_id']} has been granted {result['downloads_granted']} downloads."
                )
                
                # Notify user
                await self._notify_user_payment_approved(result['user_telegram_id'])
            else:
                await update.callback_query.edit_message_text(
                    f"Error approving payment: {result.get('error', 'Unknown error')}"
                )
        except Exception as e:
            logger.error(f"Error approving payment: {e}")
            await update.callback_query.edit_message_text("Error approving payment.")
    
    async def _reject_payment(self, update: Update, context: ContextTypes.DEFAULT_TYPE, payment_id: int):
        """Reject a payment"""
        try:
            result = await self.payment_manager.reject_payment(payment_id, update.effective_user.id, "Rejected by admin")
            
            if result['success']:
                await update.callback_query.edit_message_text(
                    f"Payment rejected!\n\n"
                    f"User {result['user_telegram_id']} has been notified."
                )
                
                # Notify user
                await self._notify_user_payment_rejected(result['user_telegram_id'])
            else:
                await update.callback_query.edit_message_text(
                    f"Error rejecting payment: {result.get('error', 'Unknown error')}"
                )
        except Exception as e:
            logger.error(f"Error rejecting payment: {e}")
            await update.callback_query.edit_message_text("Error rejecting payment.")
    
    async def _notify_user_payment_approved(self, user_telegram_id: int):
        """Notify user that payment was approved"""
        try:
            # This would send a message to the user
            # For now, we'll just log it
            logger.info(f"Payment approved for user {user_telegram_id}")
        except Exception as e:
            logger.error(f"Error notifying user: {e}")
    
    async def _notify_user_payment_rejected(self, user_telegram_id: int):
        """Notify user that payment was rejected"""
        try:
            # This would send a message to the user
            # For now, we'll just log it
            logger.info(f"Payment rejected for user {user_telegram_id}")
        except Exception as e:
            logger.error(f"Error notifying user: {e}")
    
    async def _is_admin(self, telegram_id: int) -> bool:
        """Check if user is admin"""
        db = get_db_session()
        try:
            admin = db.query(Admin).filter(Admin.telegram_id == telegram_id, Admin.is_active == True).first()
            return admin is not None
        except Exception as e:
            logger.error(f"Error checking admin status: {e}")
            return False
        finally:
            db.close()
    
    async def _add_admin(self, telegram_id: int):
        """Add new admin"""
        db = get_db_session()
        try:
            # Check if admin already exists
            existing_admin = db.query(Admin).filter(Admin.telegram_id == telegram_id).first()
            if existing_admin:
                existing_admin.is_active = True
            else:
                admin = Admin(telegram_id=telegram_id)
                db.add(admin)
            db.commit()
        except Exception as e:
            logger.error(f"Error adding admin: {e}")
            raise
        finally:
            db.close()
    
    async def _get_total_users(self) -> int:
        """Get total number of users"""
        db = get_db_session()
        try:
            return db.query(User).count()
        except Exception as e:
            logger.error(f"Error getting total users: {e}")
            return 0
        finally:
            db.close()
    
    async def run(self):
        """Run the admin panel"""
        # Create application
        self.application = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()
        
        # Add handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("payments", self.payments_command))
        self.application.add_handler(CommandHandler("users", self.users_command))
        self.application.add_handler(CommandHandler("addadmin", self.addadmin_command))
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))
        
        # Start the admin panel
        logger.info("Starting Admin Panel...")
        await self.application.run_polling()


async def main():
    """Main function"""
    admin_panel = AdminPanel()
    await admin_panel.run()


if __name__ == "__main__":
    asyncio.run(main())
