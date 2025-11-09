import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
from dotenv import load_dotenv
import json

# ==============================
# 🔹 Завантаження токенів з .env
# ==============================
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

if not TELEGRAM_TOKEN:
    raise ValueError("Відсутній TELEGRAM_TOKEN у .env")

logging.basicConfig(level=logging.INFO)

# ======================================
# 🔹 Завантаження даних FAQ і посилань Azure
# ======================================
with open("faq.json", "r", encoding="utf-8") as f:
    faq_data = json.load(f)

with open("azure_links.json", "r", encoding="utf-8") as f:
    AZURE_LINKS = json.load(f)


# ======================================
# 🔹 Пошук відповіді у локальній базі знань
# ======================================
def get_faq_answer(question: str) -> str | None:
    """
    Повертає відповідь з faq.json, якщо знайдено відповідне питання.
    """
    for item in faq_data:
        if question.lower() in item["question"].lower():
            # Формуємо відповідь тільки з тексту і прикладів
            answer_text = item.get("answer_hint", "")

            examples = item.get("examples", [])
            if examples:
                examples_text = "\n\nПриклади:\n" + "\n".join(f"- {ex}" for ex in examples)
                answer_text += examples_text

            return answer_text

    return None


# ======================================
# 🔹 Основна логіка обробки повідомлень
# ======================================
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text.strip()

    # Отримуємо відповідь з бази
    answer = get_faq_answer(user_text)

    if answer:
        # Якщо знайдено — надсилаємо тільки відповідь (без посилань)
        await update.message.reply_text(answer)
    else:
        # Якщо не знайдено — дружнє повідомлення + корисні посилання
        not_found_text = (
            "Вибачте, я не знайшов точної відповіді на ваше питання. "
            "Але нижче є офіційні матеріали Microsoft Azure, "
            "де ви, ймовірно, знайдете потрібну інформацію 👇"
        )

        links_text = "\n\n🔗 Корисні посилання по Azure:\n" + "\n".join(
            f"- {link['title']}: {link['url']}" for link in AZURE_LINKS
        )

        await update.message.reply_text(not_found_text + links_text)


# ======================================
# 🔹 Команда /start — привітання користувача
# ======================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start — показує короткий список прикладів питань."""
    faq_questions = [item["question"] for item in faq_data][:5]
    questions_text = "\n".join(f"- {q}" for q in faq_questions)

    await update.message.reply_text(
        "Привіт! Я AI-Bot для FAQ по Microsoft Azure.\n"
        "Можете задати мені будь-яке питання.\n\n"
        "Наприклад, ви можете спитати:\n" + questions_text
    )


# ======================================
# 🔹 Запуск Telegram-бота
# ======================================
if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logging.info("Бот запущено. Очікування повідомлень...")
    app.run_polling(stop_signals=None)
