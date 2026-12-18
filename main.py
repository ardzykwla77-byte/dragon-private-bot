import os
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN_PRIVATE")
DATA_FILE = "dragon_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"users": {}}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_user(data, user_id, username=""):
    users = data["users"]
    uid = str(user_id)
    if uid not in users:
        users[uid] = {"username": username, "points": 0, "balance": 0}
    return users[uid]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    data = load_data()
    get_user(data, user.id, user.username or "")
    save_data(data)
    keyboard = [
        [InlineKeyboardButton("💰 رصيدي", callback_data="balance")],
        [InlineKeyboardButton("⭐ نقاطي", callback_data="points")],
        [InlineKeyboardButton("👤 حسابي", callback_data="profile")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    text = f"🐉 اهلا بيك يا {user.first_name} في بوتك الخاص\n\nاختر من القائمة:"
    if update.message:
        await update.message.reply_text(text, reply_markup=reply_markup)
    elif update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=reply_markup)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = query.from_user
    data = load_data()
    u = get_user(data, user.id, user.username or "")
    save_data(data)
    if query.data == "balance":
        text = f"💰 رصيدك: {u['balance']} جنيه"
    elif query.data == "points":
        text = f"⭐ نقاطك: {u['points']}"
    elif query.data == "profile":
        text = f"👤 حسابك:\nالاسم: {user.first_name}\nاليوزر: @{user.username or 'بدون'}\nالايدي: {user.id}"
    else:
        text = "🐉 بوتك الخاص"
    keyboard = [[InlineKeyboardButton("🔙 رجوع", callback_data="back")]]
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def back_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

def main():
    if not TOKEN:
        print("ERROR: BOT_TOKEN_PRIVATE is missing")
        return
    print("Private bot running...")
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(back_handler, pattern="^back$"))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.run_polling()

if __name__ == "__main__":
    main()
