import os
from telegram import (
    Update,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
MINI_APP_URL = os.environ.get("MINI_APP_URL", "https://johnmoney09.github.io/Bingo/")

# ለሙከራ ብቻ (በፕሮዳክሽን ጊዜ ወደ PostgreSQL/SQLite ቀይር)
USERS = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    keyboard = ReplyKeyboardMarkup(
        [
            [KeyboardButton("📱 ስልክ ቁጥርን ያጋሩ (Share Phone Number)", request_contact=True)],
            [KeyboardButton("🎮 Play Bingo", web_app=WebAppInfo(url=MINI_APP_URL))],
        ],
        resize_keyboard=True,
    )
    text = (
        f"👋 እንኳን ደህና መጡ {user.first_name}!\n\n"
        "🎁 50.00 ETB (Demo) የመመዝገቢያ ቦነስ ለማግኘት እና ጨዋታውን ለመክፈት "
        "ከታች ያለውን ቁልፍ ተጭነው ስልክ ቁጥርዎን ያጋሩ።"
    )
    await update.message.reply_text(text, reply_markup=keyboard)


async def handle_contact(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    contact = update.message.contact
    user = update.effective_user
    if not contact or contact.user_id != user.id:
        await update.message.reply_text("⚠️ እባክዎ የራስዎን ስልክ ቁጥር ብቻ ያጋሩ።")
        return

    phone = contact.phone_number
    is_new = user.id not in USERS
    if is_new:
        USERS[user.id] = {"phone": phone, "balance": 50.0}
        bonus_msg = "የመመዝገቢያ ቦነስ: 50.00 ETB (Demo) ተሰጥቷል!"
    else:
        USERS[user.id]["phone"] = phone
        bonus_msg = f"ቀድሞ ተመዝግበዋል። ቀሪ ሂሳብ: {USERS[user.id]['balance']:.2f} ETB (Demo)"

    inline_kb = InlineKeyboardMarkup(
        [[InlineKeyboardButton("🎮 Play Bingo (Demo)", web_app=WebAppInfo(url=MINI_APP_URL))]]
    )
    await update.message.reply_text(
        f"✅ ስልክ ቁጥር ተረጋግጧል: {phone}\n🎁 {bonus_msg}",
        reply_markup=inline_kb,
    )


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing.")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.CONTACT, handle_contact))
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
