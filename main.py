import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

import google.generativeai as genai


# =========================
# إعدادات المفاتيح من Render
# =========================

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


if not TELEGRAM_TOKEN:
    raise ValueError("Missing TELEGRAM_TOKEN")

if not GEMINI_API_KEY:
    raise ValueError("Missing GEMINI_API_KEY")


# =========================
# إعداد Gemini
# =========================

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel(
    "gemini-1.5-flash"
)


# =========================
# إعداد التسجيل
# =========================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)


# ذاكرة بسيطة للمحادثات
user_history = {}


# =========================
# /start
# =========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        [
            InlineKeyboardButton(
                "💬 محادثة",
                callback_data="chat"
            )
        ],
        [
            InlineKeyboardButton(
                "❓ مساعدة",
                callback_data="help"
            )
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "أهلاً بك 👋\n"
        "أنا مساعد ذكاء اصطناعي.\n"
        "أرسل أي سؤال وسأحاول مساعدتك.",
        reply_markup=reply_markup
    )


# =========================
# الأزرار
# =========================

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    await query.answer()

    if query.data == "help":

        await query.message.reply_text(
            "الأوامر:\n\n"
            "/start تشغيل البوت\n"
            "/help المساعدة\n\n"
            "يمكنك إرسال أي سؤال مباشرة."
        )

    elif query.data == "chat":

        await query.message.reply_text(
            "💬 اكتب رسالتك الآن."
        )


# =========================
# الردود
# =========================

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.message.from_user.id
    text = update.message.text

    if user_id not in user_history:
        user_history[user_id] = []

    user_history[user_id].append(
        f"المستخدم: {text}"
    )


    prompt = """
أنت مساعد ذكاء اصطناعي متقدم.
أجب بدقة ووضوح.
إذا لم تعرف قل لا أعرف.
"""

    conversation = "\n".join(
        user_history[user_id][-10:]
    )


    try:

        response = model.generate_content(
            prompt + "\n" + conversation
        )

        answer = response.text


        user_history[user_id].append(
            f"المساعد: {answer}"
        )


        await update.message.reply_text(
            answer
        )


    except Exception as e:

        logging.error(e)

        await update.message.reply_text(
            "حدث خطأ أثناء الاتصال بالذكاء الاصطناعي."
        )


# =========================
# تشغيل البوت
# =========================

def main():

    app = Application.builder().token(
        TELEGRAM_TOKEN
    ).build()


    app.add_handler(
        CommandHandler(
            "start",
            start
        )
    )


    app.add_handler(
        CallbackQueryHandler(
            buttons
        )
    )


    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            chat
        )
    )


    print("Bot is running...")


    app.run_polling()


if __name__ == "__main__":
    main()
