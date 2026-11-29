import asyncio
import logging
import os
from anthropic import Anthropic
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ─── Config ───────────────────────────────────────────────
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
ALLOWED_USER_IDS = set()  # Bo'sh = hamma foydalana oladi. ID qo'shish: {123456789}
MAX_HISTORY = 20

# ─── Clients ──────────────────────────────────────────────
anthropic = Anthropic(api_key=ANTHROPIC_API_KEY)

# ─── Memory ───────────────────────────────────────────────
user_sessions: dict[int, list[dict]] = {}

SYSTEM_PROMPT = """Sen aqlli va do'stona AI yordamchisan.
Foydalanuvchi bilan o'zbek tilida muloqot qil, agar u o'zbek tilida yozsa.
Agar u boshqa tilda yozsa, shu tilda javob ber.
Qisqa, aniq va foydali javoblar ber."""


def get_history(user_id: int) -> list[dict]:
    if user_id not in user_sessions:
        user_sessions[user_id] = []
    return user_sessions[user_id]


def add_to_history(user_id: int, role: str, content: str) -> None:
    history = get_history(user_id)
    history.append({"role": role, "content": content})
    if len(history) > MAX_HISTORY:
        user_sessions[user_id] = history[-MAX_HISTORY:]


def is_allowed(user_id: int) -> bool:
    if not ALLOWED_USER_IDS:
        return True
    return user_id in ALLOWED_USER_IDS


async def ask_claude(user_id: int, user_message: str) -> str:
    add_to_history(user_id, "user", user_message)
    history = get_history(user_id)

    try:
        response = anthropic.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=history,
        )
        reply = response.content[0].text
        add_to_history(user_id, "assistant", reply)
        return reply

    except Exception as e:
        logger.error(f"Claude API xatosi: {e}")
        user_sessions[user_id] = get_history(user_id)[:-1]
        return "Xatolik yuz berdi. Iltimos qayta urinib ko'ring."


# ─── Handlers ─────────────────────────────────────────────
async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not is_allowed(user.id):
        await update.message.reply_text("Sizga ruxsat berilmagan.")
        return
    await update.message.reply_text(
        f"Salom {user.first_name}! Men sizning shaxsiy AI yordamchingizman. "
        "Menga istalgan savol bering — javob beraman."
    )


async def reset_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    if not is_allowed(user_id):
        return
    user_sessions[user_id] = []
    await update.message.reply_text("Suhbat tarixi tozalandi. Yangi suhbat boshlashingiz mumkin.")


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not is_allowed(user.id):
        await update.message.reply_text("Sizga ruxsat berilmagan.")
        return

    user_text = update.message.text
    if not user_text:
        return

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action="typing"
    )

    reply = await ask_claude(user.id, user_text)
    await update.message.reply_text(reply)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error(f"Xatolik: {context.error}", exc_info=context.error)


# ─── Main ─────────────────────────────────────────────────
def main() -> None:
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start_handler))
    app.add_handler(CommandHandler("reset", reset_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))
    app.add_error_handler(error_handler)

    logger.info("Bot ishga tushdi...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
