# ============================================
# 🎬 MOVIE BOT - Complete Code
# ============================================

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, ContextTypes, CallbackQueryHandler
)

# ============================================
# ✅ এখানে আপনার তথ্য বসান
# ============================================
BOT_TOKEN = "8021213351:AAEn19umWbFpWtcn7d6L3sCdSTtn5lWgsNE"
MOVIE_CHANNEL_ID = -1003960566883   # Movie Channel ID
REQUEST_GROUP_ID = -5192807706   # Request Log Group ID
ADMIN_ID = 7986824889                # আপনার Telegram User ID
ADMIN_USERNAME = "pandafymov"   # @ ছাড়া

# Request গুলো সাময়িক সেভ রাখার জন্য
requests_db = {}

# ============================================
# /start command
# ============================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    keyboard = [
        [InlineKeyboardButton("🎬 Movie Request করুন", callback_data="request_movie")],
        [InlineKeyboardButton("📋 আমার Requests দেখুন", callback_data="my_requests")],
        [InlineKeyboardButton("📞 Admin Contact", url=f"https://t.me/{ADMIN_USERNAME}")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"🎬 *স্বাগতম {user.first_name}!*\n\n"
        f"আমাদের Movie Bot এ আপনাকে স্বাগতম! 🍿\n\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"✅ যেকোনো Movie Request করুন\n"
        f"✅ Upload হলে আপনাকে জানানো হবে\n"
        f"✅ সম্পূর্ণ বিনামূল্যে!\n"
        f"━━━━━━━━━━━━━━━━\n\n"
        f"নিচের বাটনে ক্লিক করুন 👇",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

# ============================================
# Button Handler
# ============================================
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = query.from_user

    # Movie Request বাটন
    if query.data == "request_movie":
        await query.message.reply_text(
            "🎬 *Movie Request*\n\n"
            "অনুগ্রহ করে Movie র নাম লিখুন:\n"
            "_(যেমন: Avengers Endgame 2019)_\n\n"
            "⚠️ বাংলা বা English যেকোনো ভাষায় লিখতে পারবেন",
            parse_mode="Markdown"
        )
        context.user_data["state"] = "waiting_for_movie_name"

    # আমার Requests দেখুন বাটন
    elif query.data == "my_requests":
        user_requests = [
            f"🎬 {v['movie_name']} — {v['status']}"
            for k, v in requests_db.items()
            if v["user_id"] == user.id
        ]
        
        if user_requests:
            text = "📋 *আপনার Requests:*\n\n" + "\n".join(user_requests)
        else:
            text = "❌ আপনার কোনো Request নেই।\nএকটু Request করুন! 🎬"
        
        await query.message.reply_text(text, parse_mode="Markdown")

# ============================================
# Message Handler (User এর লেখা message)
# ============================================
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text
    state = context.user_data.get("state")

    # ── Movie Request নেওয়া ──
    if state == "waiting_for_movie_name":
        request_id = f"REQ{update.message.message_id}"
        
        # Database এ সেভ করুন
        requests_db[request_id] = {
            "user_id": user.id,
            "user_name": user.first_name,
            "username": user.username or "নেই",
            "movie_name": text,
            "status": "⏳ Pending"
        }

        # User কে Confirm করুন
        await update.message.reply_text(
            f"✅ *Request পাওয়া গেছে!*\n\n"
            f"🎬 Movie: *{text}*\n"
            f"🆔 Request ID: `{request_id}`\n"
            f"📊 Status: ⏳ Pending\n\n"
            f"Movie available হলে আপনাকে এখানেই জানানো হবে। ধন্যবাদ! 🙏",
            parse_mode="Markdown"
        )

        # Admin কে Notify করুন
        await context.bot.send_message(
            chat_id=REQUEST_GROUP_ID,
            text=f"🔔 *নতুন Movie Request!*\n\n"
                 f"👤 Name: {user.first_name}\n"
                 f"🆔 User ID: `{user.id}`\n"
                 f"📱 Username: @{user.username}\n"
                 f"🎬 Movie: *{text}*\n"
                 f"📋 Request ID: `{request_id}`\n\n"
                 f"📤 Movie পাঠাতে এই command ব্যবহার করুন:\n"
                 f"`/send {user.id} movie_link_এখানে`",
            parse_mode="Markdown"
        )

        context.user_data["state"] = None

    else:
        # অন্য কোনো message হলে
        await update.message.reply_text(
            "🤖 আমি বুঝতে পারিনি!\n\n"
            "/start চাপুন এবং বাটন ব্যবহার করুন। 😊"
        )

# ============================================
# Admin Command: Movie Link পাঠান
# /send USER_ID movie_link
# ============================================
async def send_movie(update: Update, context: ContextTypes.DEFAULT_TYPE):
    
    # শুধু Admin পাঠাতে পারবে
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ আপনি Admin না!")
        return

    args = context.args
    if len(args) < 2:
        await update.message.reply_text(
            "⚠️ সঠিক format:\n"
            "`/send USER_ID movie_link`\n\n"
            "যেমন:\n"
            "`/send 123456789 https://t.me/yourchannel/5`",
            parse_mode="Markdown"
        )
        return

    target_user_id = int(args[0])
    movie_link = " ".join(args[1:])

    try:
        await context.bot.send_message(
            chat_id=target_user_id,
            text=f"🎉 *আপনার requested movie পাওয়া গেছে!*\n\n"
                 f"👇 নিচের link এ ক্লিক করুন:\n"
                 f"{movie_link}\n\n"
                 f"🍿 উপভোগ করুন! আরো Movie চাইলে /start করুন।",
            parse_mode="Markdown"
        )
        await update.message.reply_text("✅ Movie link সফলভাবে পাঠানো হয়েছে!")

    except Exception as e:
        await update.message.reply_text(f"❌ Error হয়েছে: {e}")

# ============================================
# Admin Command: সব Request দেখুন
# /requests
# ============================================
async def view_requests(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    if not requests_db:
        await update.message.reply_text("📭 এখনো কোনো Request নেই।")
        return

    text = "📋 *সব Requests:*\n\n"
    for req_id, data in requests_db.items():
        text += (
            f"🆔 `{req_id}`\n"
            f"👤 {data['user_name']} (@{data['username']})\n"
            f"🎬 {data['movie_name']}\n"
            f"📊 {data['status']}\n"
            f"───────────\n"
        )

    await update.message.reply_text(text, parse_mode="Markdown")

# ============================================
# Bot চালু করুন
# ============================================
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Handlers যোগ করুন
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("send", send_movie))
    app.add_handler(CommandHandler("requests", view_requests))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ Bot চালু হয়েছে! চালু রাখুন...")
    app.run_polling()

if __name__ == "__main__":
    main()