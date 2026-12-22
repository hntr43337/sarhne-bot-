import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

ADMINS = {8765719447, 8959333565}
REPLY_MAP = {}  # (admin_chat_id, admin_message_id) -> user_id

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلاً بك في صراحة! اكتب رسالتك وسيتم إرسالها بسرية.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.text:
        return

    sender_id = msg.from_user.id

    # رد الأدمن على رسالة محولة
    if sender_id in ADMINS and msg.reply_to_message:
        key = (msg.chat_id, msg.reply_to_message.message_id)
        target_user_id = REPLY_MAP.get(key)
        if target_user_id:
            await context.bot.send_message(
                chat_id=target_user_id,
                text=f"رد الإدارة:\n{msg.text}"
            )
            await msg.reply_text("تم إرسال ردك.")
        return

    # رسالة مجهولة من مستخدم
    if sender_id not in ADMINS:
        for admin_id in ADMINS:
            sent = await context.bot.send_message(
                chat_id=admin_id,
                text=f"رسالة جديدة مجهولة:\n\n{msg.text}\n\n(اعمل Reply على الرسالة دي للرد)"
            )
            REPLY_MAP[(admin_id, sent.message_id)] = sender_id
        await msg.reply_text("تم إرسال رسالتك بنجاح.")

def main():
    token = os.environ["BOT_TOKEN"]
    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()
