import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
import openai
from dotenv import load_dotenv
import json

# ----------------------------
# Завантаження ключів
# ----------------------------
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
openai.api_key = OPENAI_API_KEY

if not TELEGRAM_TOKEN or not OPENAI_API_KEY:
    raise ValueError("Відсутні TELEGRAM_TOKEN або OPENAI_API_KEY у .env")

# ----------------------------
# Логування
# ----------------------------
logging.basicConfig(level=logging.INFO)

# ----------------------------
# Завантаження FAQ
# ----------------------------
with open("faq.json", "r", encoding="utf-8") as f:
    faq_data = json.load(f)

# ----------------------------
# Пошук відповіді у FAQ
# ----------------------------
def get_faq_answer(question: str) -> str | None:
    for item in faq_data:
        if question.lower() in item["question"].lower():
            links_text = "\n\nКорисні посилання:\n" + "\n".join(item.get("links", []))
            return item["answer_hint"] + links_text
    return None

# ----------------------------
# Обробка повідомлень
# ----------------------------
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    answer = get_faq_answer(user_text)

    if not answer:
        try:
            response = openai.Completion.create(
                model="text-davinci-003",
                prompt=(
                    f"Ти помічник IT-експерта з Azure. "
                    f"Дай дружню та професійну відповідь на питання: {user_text}. "
                    f"Відповідь має бути короткою, зрозумілою та правдивою."
                ),
                max_tokens=150
            )
            answer = response.choices[0].text.strip()
        except Exception as e:
            logging.error(f"Помилка OpenAI: {e}")
            answer = "Вибачте, сталася помилка при генерації відповіді."

    await update.message.reply_text(answer)

# ----------------------------
# Команда /start
# ----------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привіт! Я AI-Bot для FAQ по Microsoft Azure.\n"
        "Задайте мені будь-яке питання."
    )

# ----------------------------
# Запуск бота
# ----------------------------
if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    # Обробники
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logging.info("Бот запущено. Очікування повідомлень...")
    app.run_polling(stop_signals=None)
