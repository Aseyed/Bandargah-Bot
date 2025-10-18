# BandargahBot Payment System Guide

## Overview

BandargahBot includes a comprehensive payment system that allows users to:

1. **Start with 3 free trial downloads**
2. **Purchase additional downloads** for $5 (20 downloads)
3. **Submit payment receipts** for admin verification
4. **Receive approved downloads** after payment confirmation

## User Flow

### 1. First Time Users

When a user starts the bot for the first time:

1. **Language Selection**: User chooses between English and Persian
2. **Trial Downloads**: User receives 3 free downloads
3. **Download Usage**: User can download content until trial is exhausted

### 2. Trial Exhausted

When trial downloads are used up:

1. **Payment Instructions**: Bot shows card number and payment amount
2. **Receipt Submission**: User sends photo of payment receipt
3. **Admin Verification**: Admin reviews and approves/rejects payment
4. **Download Access**: User receives 20 additional downloads after approval

## Payment Process

### For Users

1. **Send Payment**: Transfer $5 to the provided card number
2. **Take Receipt Photo**: Capture a clear photo of the payment receipt
3. **Submit Receipt**: Send the photo to the bot
4. **Wait for Approval**: Admin will review within 24 hours
5. **Receive Downloads**: Get 20 additional downloads after approval

### User Interface Flow

```
User: [After exhausting trial downloads]
Bot: ❌ Free downloads exhausted!
Bot: 💳 Payment Instructions:
Bot: 1. Send $5 to card number: 1234-5678-9012-3456
Bot: 2. Take a clear photo of the receipt
Bot: 3. Send the receipt photo to this bot
Bot: 4. Wait for admin approval (usually within 24 hours)

User: [Sends receipt photo]
Bot: 📸 Receipt received!
Bot: Your payment receipt has been submitted for verification.
Bot: Please wait for admin approval (usually within 24 hours).

[After admin approval]
Bot: ✅ Payment approved!
Bot: Your payment has been verified. You now have 20 additional downloads available.
Bot: Thank you for your purchase!
```

### For Admins

1. **Receive Notification**: Get notified of new payment receipts
2. **Review Receipt**: Check the payment receipt photo
3. **Approve/Reject**: Make decision based on receipt validity
4. **Grant Downloads**: User receives downloads after approval

## Admin Panel

### Setup

1. **Add Admin**: Use `/addadmin <user_id>` command
2. **Admin Access**: Only added admins can access admin features
3. **Admin Commands**: Available in separate admin bot instance

### Admin Commands

- `/start` - Admin panel overview
- `/payments` - View pending payments
- `/users` - View user statistics
- `/addadmin <user_id>` - Add new admin

### Payment Management

1. **View Pending**: See all pending payment receipts
2. **Review Receipts**: Check payment receipt photos
3. **Approve/Reject**: Make decisions on payment validity
4. **User Notification**: Users are automatically notified of decisions

### Admin Interface Flow

```
Admin: /start
Bot: 🔧 Admin Panel
Bot: 📊 Statistics:
Bot: • Pending payments: 3
Bot: • Total users: 150
Bot: Commands:
Bot: /payments - View pending payments
Bot: /users - View user statistics
Bot: /addadmin <user_id> - Add new admin

Admin: /payments
Bot: 💳 Payment Details
Bot: User: John Doe (@johndoe)
Bot: User ID: 123456789
Bot: Amount: $5.00
Bot: Date: 2024-01-15 14:30
Bot: Payment ID: 42
Bot: [Shows receipt photo]
Bot: [✅ Approve] [❌ Reject] [🔙 Back]

Admin: [Clicks Approve]
Bot: Payment approved!
Bot: User 123456789 has been granted 20 downloads.
```

## Configuration

### Environment Variables

```env
# Payment System
TRIAL_DOWNLOADS=3
PAID_DOWNLOADS=20
PAYMENT_AMOUNT=500
CARD_NUMBER=1234-5678-9012-3456

# Admin Settings
ADMIN_TELEGRAM_ID=your_admin_telegram_id
```

### Database Tables

- **users**: User information and download quotas
- **payments**: Payment records and receipt information
- **admins**: Admin user management

## Multi-Language Support

### Supported Languages

- **English**: Default language
- **Persian (Farsi)**: Full RTL support

### Language Features

- **Automatic Detection**: Users choose language on first use
- **Settings Menu**: Users can change language anytime
- **Translated Messages**: All bot messages are translated
- **RTL Support**: Proper right-to-left text handling for Persian

## User Interface

### Main Menu

- **Platforms**: View supported platforms
- **Help**: Get usage instructions
- **Settings**: Change language and view account info

### Settings Menu

- **Language**: Change bot language
- **Payment**: View payment information and submit receipts
- **Account**: View download status and remaining downloads

### Payment Interface

- **Instructions**: Clear payment instructions
- **Receipt Upload**: Easy photo submission
- **Status Updates**: Real-time payment status updates

## Security Features

### Payment Security

- **Receipt Verification**: Manual admin verification of all payments
- **Photo Storage**: Secure storage of receipt photos
- **Admin Logs**: Complete audit trail of admin actions

### User Protection

- **Rate Limiting**: Prevents abuse of download system
- **File Size Limits**: Prevents large file abuse
- **Duration Limits**: Prevents very long content downloads

## Monitoring and Analytics

### User Statistics

- **Total Users**: Count of all registered users
- **Active Users**: Users who have used the bot recently
- **Trial Users**: Users using trial downloads
- **Paid Users**: Users with paid downloads

### Payment Analytics

- **Pending Payments**: Count of payments awaiting approval
- **Approved Payments**: Count of successfully approved payments
- **Rejected Payments**: Count of rejected payments
- **Revenue Tracking**: Total payment amounts processed

## Troubleshooting

### Common Issues

1. **Payment Not Approved**
   - Check receipt photo quality
   - Verify payment amount and card number
   - Contact admin for manual review

2. **Downloads Not Available**
   - Check if trial downloads are exhausted
   - Verify payment approval status
   - Check rate limiting

3. **Language Issues**
   - Use /settings to change language
   - Restart bot conversation if needed

### Admin Issues

1. **Cannot Access Admin Panel**
   - Verify admin status in database
   - Check admin bot token
   - Ensure proper admin setup

2. **Payment Approval Issues**
   - Check receipt photo quality
   - Verify payment details
   - Review admin logs

## Best Practices

### For Users

1. **Clear Receipt Photos**: Take high-quality photos of payment receipts
2. **Correct Amount**: Ensure payment amount matches exactly
3. **Patience**: Wait for admin approval (usually within 24 hours)
4. **Contact Support**: Reach out if payment is not approved

### For Admins

1. **Quick Response**: Review payments promptly
2. **Clear Communication**: Provide clear feedback to users
3. **Documentation**: Keep records of all decisions
4. **Security**: Verify all payment receipts carefully

## Technical Implementation

### Database Schema

```sql
-- Users table with language and download tracking
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    telegram_id INTEGER UNIQUE,
    language VARCHAR(10) DEFAULT 'en',
    trial_downloads_used INTEGER DEFAULT 0,
    paid_downloads_remaining INTEGER DEFAULT 0
);

-- Payments table for receipt tracking
CREATE TABLE payments (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    telegram_id INTEGER,
    amount INTEGER,
    status VARCHAR(20) DEFAULT 'pending',
    receipt_photo_id VARCHAR(255),
    receipt_photo_path VARCHAR(500)
);

-- Admins table for access control
CREATE TABLE admins (
    id INTEGER PRIMARY KEY,
    telegram_id INTEGER UNIQUE,
    is_active BOOLEAN DEFAULT TRUE
);
```

### API Endpoints

- **Payment Submission**: Submit receipt photos
- **Admin Approval**: Approve/reject payments
- **User Status**: Check download quotas
- **Language Settings**: Manage user language preferences

## Future Enhancements

### Planned Features

1. **Multiple Payment Methods**: Support for different payment options
2. **Automated Verification**: AI-powered receipt verification
3. **Subscription Model**: Monthly/yearly subscription options
4. **Referral System**: Reward users for referring others
5. **Analytics Dashboard**: Advanced analytics for admins

### Integration Options

1. **Payment Gateways**: Integration with payment processors
2. **Webhook Support**: Real-time payment notifications
3. **API Access**: REST API for external integrations
4. **Mobile App**: Dedicated mobile application
