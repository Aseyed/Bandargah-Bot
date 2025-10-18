"""
Multi-language support for Telegram Download Bot
Supports Persian (Farsi) and English
"""

# English translations
EN = {
    # Welcome and basic messages
    'welcome': """🎵 **Welcome to BandargahBot!** 🎵

Hi {name}! I can help you download videos and audio from various platforms.

**Supported Platforms:**
• YouTube (videos & audio)
• Spotify (audio only)
• TikTok (videos)
• Instagram (videos)

**How to use:**
Just send me a link from any supported platform, and I'll download it for you!

**Commands:**
/start - Show this message
/help - Get help
/status - Check your download status
/platforms - Show supported platforms
/settings - Change language and view account info

**Note:** Downloads are limited to 10 minutes duration and 100MB file size.""",

    'help': """**How to use the bot:**

1. **Send a link** from any supported platform
2. **Wait for processing** - I'll download the content
3. **Receive the file** - I'll send it back to you

**Supported platforms:**
• YouTube: `https://youtube.com/watch?v=...`
• Spotify: `https://open.spotify.com/track/...`
• TikTok: `https://tiktok.com/@user/video/...`
• Instagram: `https://instagram.com/p/...`

**File formats:**
• Videos: MP4 (up to 720p)
• Audio: MP3 (192kbps)

**Limits:**
• Max duration: 10 minutes
• Max file size: 100MB
• Downloads per hour: 10

Need more help? Contact the bot administrator.""",

    'processing': "🔄 Processing your request... This may take a few moments.",
    'download_success': "✅ Download completed successfully!",
    'download_failed': "❌ Download failed: {error}",
    'file_too_large': "❌ File too large ({size}MB). Max size is {max_size}MB.",
    'rate_limit_exceeded': "⏳ You've reached the download limit. Please wait before making more requests.",
    'unsupported_platform': "❌ Unsupported platform. Please use a supported platform.",
    'invalid_url': "Please send a valid URL from a supported platform.\n\nUse /help for more information.",

    # Trial and payment system
    'trial_info': """🎁 **Free Trial Available!**

You have **{remaining} free downloads** remaining.

After your free downloads are used up, you can purchase more downloads:
• 20 downloads for $5
• Payment via card number
• Send receipt photo for verification""",

    'trial_exhausted': """❌ **Free downloads exhausted!**

You have used all your free downloads. To continue:

1. Send payment of $5 to card: **{card_number}**
2. Take a photo of the receipt
3. Send the receipt photo to this bot
4. Wait for admin approval

You will receive 20 additional downloads after payment verification.""",

    'payment_instructions': """💳 **Payment Instructions:**

1. Send $5 to card number: **{card_number}**
2. Take a clear photo of the receipt
3. Send the receipt photo to this bot
4. Wait for admin approval (usually within 24 hours)

After approval, you'll receive 20 additional downloads.""",

    'receipt_received': """📸 **Receipt received!**

Your payment receipt has been submitted for verification.
Please wait for admin approval (usually within 24 hours).

You will be notified once your payment is approved.""",

    'payment_approved': """✅ **Payment approved!**

Your payment has been verified. You now have **20 additional downloads** available.

Thank you for your purchase!""",

    'payment_rejected': """❌ **Payment rejected!**

Your payment receipt could not be verified. Please contact support if you believe this is an error.""",

    # Settings and language
    'settings': """⚙️ **Settings**

**Current Language:** {language}
**Downloads Remaining:** {downloads}
**Account Status:** {status}

Choose an option:""",

    'language_changed': "✅ Language changed to {language}",
    'language_selection': "🌐 **Select Language**\n\nChoose your preferred language:",

    # Commands
    'platforms': "**Supported Platforms:**\n\n• YouTube\n• Spotify\n• TikTok\n• Instagram\n\nJust send me a link from any of these platforms!",
    'status': "**Your Recent Downloads:**\n\n{downloads}",
    'no_downloads': "No recent downloads found.",

    # Admin messages
    'admin_payment_received': """🔔 **New Payment Receipt**

User: {user_name} (@{username})
User ID: {user_id}
Amount: $5
Date: {date}

Please verify the payment and approve/reject.""",

    'admin_payment_approved': "✅ Payment approved for user {user_id}",
    'admin_payment_rejected': "❌ Payment rejected for user {user_id}",

    # Buttons
    'btn_platforms': "📋 Supported Platforms",
    'btn_help': "❓ Help",
    'btn_settings': "⚙️ Settings",
    'btn_language': "🌐 Language",
    'btn_payment': "💳 Payment",
    'btn_back': "🔙 Back",
    'btn_english': "🇺🇸 English",
    'btn_persian': "🇮🇷 فارسی",
    'btn_send_receipt': "📸 Send Receipt",
    'btn_cancel': "❌ Cancel",
    'btn_approve': "✅ Approve",
    'btn_reject': "❌ Reject",
}

# Persian translations
FA = {
    # Welcome and basic messages
    'welcome': """🎵 **به ربات بندرگاه خوش آمدید!** 🎵

سلام {name}! من می‌توانم به شما در دانلود ویدیو و صدا از پلتفرم‌های مختلف کمک کنم.

**پلتفرم‌های پشتیبانی شده:**
• یوتیوب (ویدیو و صدا)
• اسپاتیفای (فقط صدا)
• تیک‌تاک (ویدیو)
• اینستاگرام (ویدیو)

**نحوه استفاده:**
فقط یک لینک از هر پلتفرم پشتیبانی شده برای من بفرستید، و من آن را دانلود می‌کنم!

**دستورات:**
/start - نمایش این پیام
/help - راهنمایی
/status - وضعیت دانلودهای شما
/platforms - نمایش پلتفرم‌های پشتیبانی شده
/settings - تغییر زبان و مشاهده اطلاعات حساب

**توجه:** دانلودها محدود به 10 دقیقه مدت زمان و 100 مگابایت حجم فایل هستند.""",

    'help': """**نحوه استفاده از ربات:**

1. **لینک بفرستید** از هر پلتفرم پشتیبانی شده
2. **منتظر پردازش باشید** - من محتوا را دانلود می‌کنم
3. **فایل را دریافت کنید** - من آن را برای شما می‌فرستم

**پلتفرم‌های پشتیبانی شده:**
• یوتیوب: `https://youtube.com/watch?v=...`
• اسپاتیفای: `https://open.spotify.com/track/...`
• تیک‌تاک: `https://tiktok.com/@user/video/...`
• اینستاگرام: `https://instagram.com/p/...`

**فرمت فایل‌ها:**
• ویدیو: MP4 (تا 720p)
• صدا: MP3 (192kbps)

**محدودیت‌ها:**
• حداکثر مدت زمان: 10 دقیقه
• حداکثر حجم فایل: 100 مگابایت
• دانلود در ساعت: 10

برای کمک بیشتر با مدیر ربات تماس بگیرید.""",

    'processing': "🔄 در حال پردازش درخواست شما... این ممکن است چند لحظه طول بکشد.",
    'download_success': "✅ دانلود با موفقیت تکمیل شد!",
    'download_failed': "❌ دانلود ناموفق: {error}",
    'file_too_large': "❌ فایل خیلی بزرگ است ({size}MB). حداکثر حجم {max_size}MB است.",
    'rate_limit_exceeded': "⏳ به حد مجاز دانلود رسیده‌اید. لطفاً قبل از درخواست بیشتر صبر کنید.",
    'unsupported_platform': "❌ پلتفرم پشتیبانی نشده. لطفاً از پلتفرم پشتیبانی شده استفاده کنید.",
    'invalid_url': "لطفاً یک لینک معتبر از پلتفرم پشتیبانی شده بفرستید.\n\nاز /help برای اطلاعات بیشتر استفاده کنید.",

    # Trial and payment system
    'trial_info': """🎁 **آزمایش رایگان در دسترس!**

شما **{remaining} دانلود رایگان** باقی‌مانده دارید.

پس از اتمام دانلودهای رایگان، می‌توانید دانلودهای بیشتری خریداری کنید:
• 20 دانلود به قیمت 5 دلار
• پرداخت از طریق شماره کارت
• ارسال عکس رسید برای تأیید""",

    'trial_exhausted': """❌ **دانلودهای رایگان تمام شد!**

شما تمام دانلودهای رایگان خود را استفاده کرده‌اید. برای ادامه:

1. مبلغ 5 دلار به کارت ارسال کنید: **{card_number}**
2. عکس رسید بگیرید
3. عکس رسید را به این ربات بفرستید
4. منتظر تأیید مدیر باشید

پس از تأیید پرداخت، 20 دانلود اضافی دریافت خواهید کرد.""",

    'payment_instructions': """💳 **دستورالعمل پرداخت:**

1. مبلغ 5 دلار به شماره کارت ارسال کنید: **{card_number}**
2. عکس واضحی از رسید بگیرید
3. عکس رسید را به این ربات بفرستید
4. منتظر تأیید مدیر باشید (معمولاً ظرف 24 ساعت)

پس از تأیید، 20 دانلود اضافی دریافت خواهید کرد.""",

    'receipt_received': """📸 **رسید دریافت شد!**

رسید پرداخت شما برای تأیید ارسال شده است.
لطفاً منتظر تأیید مدیر باشید (معمولاً ظرف 24 ساعت).

پس از تأیید پرداخت، به شما اطلاع داده خواهد شد.""",

    'payment_approved': """✅ **پرداخت تأیید شد!**

پرداخت شما تأیید شده است. اکنون **20 دانلود اضافی** در دسترس دارید.

از خرید شما متشکریم!""",

    'payment_rejected': """❌ **پرداخت رد شد!**

رسید پرداخت شما قابل تأیید نبود. اگر فکر می‌کنید این اشتباه است، با پشتیبانی تماس بگیرید.""",

    # Settings and language
    'settings': """⚙️ **تنظیمات**

**زبان فعلی:** {language}
**دانلودهای باقی‌مانده:** {downloads}
**وضعیت حساب:** {status}

گزینه‌ای انتخاب کنید:""",

    'language_changed': "✅ زبان به {language} تغییر یافت",
    'language_selection': "🌐 **انتخاب زبان**\n\nزبان مورد نظر خود را انتخاب کنید:",

    # Commands
    'platforms': "**پلتفرم‌های پشتیبانی شده:**\n\n• یوتیوب\n• اسپاتیفای\n• تیک‌تاک\n• اینستاگرام\n\nفقط یک لینک از هر یک از این پلتفرم‌ها برای من بفرستید!",
    'status': "**دانلودهای اخیر شما:**\n\n{downloads}",
    'no_downloads': "دانلود اخیری یافت نشد.",

    # Admin messages
    'admin_payment_received': """🔔 **رسید پرداخت جدید**

کاربر: {user_name} (@{username})
شناسه کاربر: {user_id}
مبلغ: 5 دلار
تاریخ: {date}

لطفاً پرداخت را تأیید و تأیید/رد کنید.""",

    'admin_payment_approved': "✅ پرداخت برای کاربر {user_id} تأیید شد",
    'admin_payment_rejected': "❌ پرداخت برای کاربر {user_id} رد شد",

    # Buttons
    'btn_platforms': "📋 پلتفرم‌های پشتیبانی شده",
    'btn_help': "❓ راهنمایی",
    'btn_settings': "⚙️ تنظیمات",
    'btn_language': "🌐 زبان",
    'btn_payment': "💳 پرداخت",
    'btn_back': "🔙 بازگشت",
    'btn_english': "🇺🇸 English",
    'btn_persian': "🇮🇷 فارسی",
    'btn_send_receipt': "📸 ارسال رسید",
    'btn_cancel': "❌ لغو",
    'btn_approve': "✅ تأیید",
    'btn_reject': "❌ رد",
}

# Language mapping
LANGUAGES = {
    'en': EN,
    'fa': FA,
    'english': EN,
    'persian': FA,
}

def get_translation(language: str, key: str, **kwargs) -> str:
    """Get translation for a specific language and key"""
    lang_code = language.lower()
    if lang_code in LANGUAGES:
        translation = LANGUAGES[lang_code].get(key, key)
    else:
        # Default to English if language not found
        translation = EN.get(key, key)
    
    # Format the translation with provided kwargs
    try:
        return translation.format(**kwargs)
    except KeyError:
        return translation

def get_supported_languages():
    """Get list of supported languages"""
    return [
        {'code': 'en', 'name': 'English', 'flag': '🇺🇸'},
        {'code': 'fa', 'name': 'فارسی', 'flag': '🇮🇷'},
    ]
