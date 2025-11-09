import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
from dotenv import load_dotenv
import json

# Завантаження токенів з .env файлу
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

if not TELEGRAM_TOKEN:
    raise ValueError("Відсутній TELEGRAM_TOKEN у .env")

logging.basicConfig(level=logging.INFO)

# Завантаження даних FAQ і посилань Azure
with open("faq.json", "r", encoding="utf-8") as f:
    faq_data = json.load(f)

with open("azure_links.json", "r", encoding="utf-8") as f:
    AZURE_LINKS = json.load(f)

def get_faq_answer(question: str) -> str | None:
    """
    Шукає відповідь на питання у локальному FAQ.
    """
    for item in faq_data:
        if question.lower() in item["question"].lower():
            answer_text = item.get("answer_hint", "")
            if item.get("links"):
                links_text = "\n\nКорисні посилання:\n" + "\n".join(item["links"])
                answer_text += links_text
            return answer_text
    return None

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text.strip()
    answer = get_faq_answer(user_text)

    if answer:
        # Якщо є відповідь у FAQ — відправляємо її
        await update.message.reply_text(answer)
    else:
        # Якщо немає — просто показуємо список корисних посилань
        links_text = "Вибачте, я не знайшов точної відповіді. Ось корисні посилання по Azure:\n" + "\n".join(
            f"- {link['title']}: {link['url']}" for link in AZURE_LINKS
        )
        await update.message.reply_text(links_text)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Команда /start — показує короткий список прикладів питань.
    """
    faq_questions = [item["question"] for item in faq_data][:5]
    questions_text = "\n".join(f"- {q}" for q in faq_questions)

    await update.message.reply_text(
        "Привіт! Я AI-Bot для FAQ по Microsoft Azure.\n"
        "Можете задати мені будь-яке питання.\n\n"
        "Наприклад, ви можете спитати:\n" + questions_text
    )

if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))  
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    logging.info("Бот запущено. Очікування повідомлень...")
    app.run_polling(stop_signals=None)
