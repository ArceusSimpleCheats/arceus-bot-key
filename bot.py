import logging
import time
from datetime import datetime, timedelta
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import os

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("TOKEN")
YOUR_USER_ID = 8130794970
SECRET = 12345
PREFIX = "key"
COOLDOWN_HOURS = 6

premium_users = {YOUR_USER_ID}
users_cooldown = {}

def generate_key(hours=6):
    expiry = int(time.time()) + (hours * 3600)
    sig = expiry + SECRET
    return f"{PREFIX}-{expiry}-{sig}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Отправь /key")

async def get_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    now = datetime.now()
    if user_id in premium_users:
        key = generate_key(9999)
        await update.message.reply_text(f"🔑 Премиум ключ:\n\n<code>{key}</code>\n\nДействует очень долго.", parse_mode='HTML')
        return
    
    last = users_cooldown.get(user_id)
    if last and (now - last) < timedelta(hours=COOLDOWN_HOURS):
        rem = timedelta(hours=COOLDOWN_HOURS) - (now - last)
        await update.message.reply_text(f"⏳ Cooldown! Ещё {rem.seconds//3600}ч {rem.seconds%3600//60}м.")
        return
    
    key = generate_key(6)
    users_cooldown[user_id] = now
    await update.message.reply_text(f"🔑 Ключ (6 часов):\n\n<code>{key}</code>", parse_mode='HTML')

async def add_premium(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != YOUR_USER_ID: return
    try:
        uid = int(context.args[0])
        premium_users.add(uid)
        await update.message.reply_text(f"✅ {uid} добавлен в премиум.")
    except:
        await update.message.reply_text("Использование: /addpremium ID")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("key", get_key))
    app.add_handler(CommandHandler("addpremium", add_premium))
    print("🤖 Bot started on Railway")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    while True:
        try:
            main()
        except Exception as e:
            print(f"Error: {e}, restarting...")
            time.sleep(5)
