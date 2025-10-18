import logging
from datetime import datetime
from typing import Dict, Any, Optional
from database import get_db_session, User, Payment, Admin

logger = logging.getLogger(__name__)


class PaymentManager:
    """
    Manages the payment system and trial downloads.
    
    Handles user download quotas, payment processing,
    and receipt verification workflow.
    """
    
    def __init__(self, trial_downloads: int = 3, paid_downloads: int = 20, payment_amount: int = 500):
        """
        Initialize payment manager with download quotas and pricing.
        
        Args:
            trial_downloads: Number of free downloads for new users
            paid_downloads: Number of downloads granted after payment
            payment_amount: Payment amount in cents
        """
        self.trial_downloads = trial_downloads
        self.paid_downloads = paid_downloads
        self.payment_amount = payment_amount  # Amount in cents ($5.00)
        self.card_number = "1234-5678-9012-3456"  # This should be configured
    
    async def check_user_downloads(self, telegram_id: int) -> Dict[str, Any]:
        """Check user's available downloads"""
        db = get_db_session()
        try:
            user = db.query(User).filter(User.telegram_id == telegram_id).first()
            
            if not user:
                return {
                    'can_download': False,
                    'trial_remaining': self.trial_downloads,
                    'paid_remaining': 0,
                    'total_remaining': self.trial_downloads,
                    'is_trial': True
                }
            
            trial_remaining = max(0, self.trial_downloads - user.trial_downloads_used)
            paid_remaining = user.paid_downloads_remaining
            total_remaining = trial_remaining + paid_remaining
            
            return {
                'can_download': total_remaining > 0,
                'trial_remaining': trial_remaining,
                'paid_remaining': paid_remaining,
                'total_remaining': total_remaining,
                'is_trial': trial_remaining > 0,
                'trial_used': user.trial_downloads_used,
                'paid_used': self.paid_downloads - paid_remaining
            }
        except Exception as e:
            logger.error(f"Error checking user downloads: {e}")
            return {
                'can_download': False,
                'trial_remaining': 0,
                'paid_remaining': 0,
                'total_remaining': 0,
                'is_trial': False
            }
        finally:
            db.close()
    
    async def use_download(self, telegram_id: int) -> bool:
        """Use one download from user's quota"""
        db = get_db_session()
        try:
            user = db.query(User).filter(User.telegram_id == telegram_id).first()
            
            if not user:
                return False
            
            # Check if user has trial downloads remaining
            if user.trial_downloads_used < self.trial_downloads:
                user.trial_downloads_used += 1
                db.commit()
                return True
            
            # Check if user has paid downloads remaining
            if user.paid_downloads_remaining > 0:
                user.paid_downloads_remaining -= 1
                db.commit()
                return True
            
            return False
        except Exception as e:
            logger.error(f"Error using download: {e}")
            return False
        finally:
            db.close()
    
    async def submit_payment_receipt(self, telegram_id: int, photo_file_id: str, photo_path: str) -> Dict[str, Any]:
        """Submit payment receipt for verification"""
        db = get_db_session()
        try:
            user = db.query(User).filter(User.telegram_id == telegram_id).first()
            
            if not user:
                return {
                    'success': False,
                    'error': 'User not found'
                }
            
            # Check if user already has a pending payment
            pending_payment = db.query(Payment).filter(
                Payment.telegram_id == telegram_id,
                Payment.status == "pending"
            ).first()
            
            if pending_payment:
                return {
                    'success': False,
                    'error': 'You already have a pending payment. Please wait for it to be processed.'
                }
            
            # Create new payment record
            payment = Payment(
                user_id=user.id,
                telegram_id=telegram_id,
                amount=self.payment_amount,
                status="pending",
                receipt_photo_id=photo_file_id,
                receipt_photo_path=photo_path
            )
            
            db.add(payment)
            db.commit()
            
            # Notify admins
            await self._notify_admins_payment_received(user, payment)
            
            return {
                'success': True,
                'payment_id': payment.id
            }
        except Exception as e:
            logger.error(f"Error submitting payment receipt: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            db.close()
    
    async def approve_payment(self, payment_id: int, admin_telegram_id: int) -> Dict[str, Any]:
        """Approve a payment and grant downloads"""
        db = get_db_session()
        try:
            payment = db.query(Payment).filter(Payment.id == payment_id).first()
            
            if not payment:
                return {
                    'success': False,
                    'error': 'Payment not found'
                }
            
            if payment.status != "pending":
                return {
                    'success': False,
                    'error': 'Payment already processed'
                }
            
            # Update payment status
            payment.status = "approved"
            payment.processed_at = datetime.utcnow()
            payment.processed_by = admin_telegram_id
            
            # Grant downloads to user
            user = db.query(User).filter(User.telegram_id == payment.telegram_id).first()
            if user:
                user.paid_downloads_remaining += self.paid_downloads
            
            db.commit()
            
            return {
                'success': True,
                'user_telegram_id': payment.telegram_id,
                'downloads_granted': self.paid_downloads
            }
        except Exception as e:
            logger.error(f"Error approving payment: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            db.close()
    
    async def reject_payment(self, payment_id: int, admin_telegram_id: int, reason: str = None) -> Dict[str, Any]:
        """Reject a payment"""
        db = get_db_session()
        try:
            payment = db.query(Payment).filter(Payment.id == payment_id).first()
            
            if not payment:
                return {
                    'success': False,
                    'error': 'Payment not found'
                }
            
            if payment.status != "pending":
                return {
                    'success': False,
                    'error': 'Payment already processed'
                }
            
            # Update payment status
            payment.status = "rejected"
            payment.processed_at = datetime.utcnow()
            payment.processed_by = admin_telegram_id
            payment.admin_notes = reason
            
            db.commit()
            
            return {
                'success': True,
                'user_telegram_id': payment.telegram_id
            }
        except Exception as e:
            logger.error(f"Error rejecting payment: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            db.close()
    
    async def _notify_admins_payment_received(self, user, payment):
        """Notify admins about new payment receipt"""
        # This would be implemented to send notifications to admin users
        # For now, we'll just log it
        logger.info(f"New payment receipt from user {user.telegram_id} for payment {payment.id}")
    
    def get_payment_info(self) -> Dict[str, Any]:
        """Get payment information for display"""
        return {
            'card_number': self.card_number,
            'amount': self.payment_amount / 100,  # Convert cents to dollars
            'downloads': self.paid_downloads,
            'trial_downloads': self.trial_downloads
        }
    
    async def get_pending_payments(self) -> list:
        """Get all pending payments for admin review"""
        db = get_db_session()
        try:
            payments = db.query(Payment).filter(Payment.status == "pending").all()
            return [
                {
                    'id': payment.id,
                    'user_telegram_id': payment.telegram_id,
                    'amount': payment.amount,
                    'created_at': payment.created_at,
                    'receipt_photo_id': payment.receipt_photo_id,
                    'receipt_photo_path': payment.receipt_photo_path
                }
                for payment in payments
            ]
        except Exception as e:
            logger.error(f"Error getting pending payments: {e}")
            return []
        finally:
            db.close()
