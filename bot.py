import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ConversationHandler, filters, ContextTypes

TOKEN = os.getenv("TELEGRAM_TOKEN")
URL, NAME, SCHOOL = range(3)

async def start(update, ctx):
    await update.message.reply_text("أرسل رابط SheerID (يبدأ بـ https://services.sheerid.com/verify/)")
    return URL

async def get_url(update, ctx):
    text = update.message.text.strip()
    if not text.startswith("https://services.sheerid.com/"):
        await update.message.reply_text("رابط غير صالح. أعد الإرسال.")
        return URL
    ctx.user_data["url"] = text
    await update.message.reply_text("الاسم الكامل كما في بطاقة الطالب؟")
    return NAME

async def get_name(update, ctx):
    ctx.user_data["name"] = update.message.text.strip()
    await update.message.reply_text("اسم الجامعة بالإنجليزية؟")
    return SCHOOL

async def get_school(update, ctx):
    ctx.user_data["school"] = update.message.text.strip()
    d = ctx.user_data
    await update.message.reply_text(
        "✅ جاهز.\n\n"
        f"افتح هذا الرابط في متصفح هاتفك:\n{d['url']}\n\n"
        f"ستحتاج:\n• الاسم: {d['name']}\n• الجامعة: {d['school']}\n• إيميل الجامعة\n• تاريخ الميلاد\n\n"
        "بعد نجاح التحقق، ستحول تلقائياً إلى Google لإكمال التفعيل بالبطاقة."
    )
    return ConversationHandler.END

async def cancel(update, ctx):
    await update.message.reply_text("ألغيت. /start للبدء من جديد.")
    return ConversationHandler.END

def main():
    if not TOKEN:
        raise SystemExit("TELEGRAM_TOKEN missing")
    app = Application.builder().token(TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            URL: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_url)],
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            SCHOOL: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_school)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    app.add_handler(conv)
    app.run_polling()

if __name__ == "__main__":
    main()
