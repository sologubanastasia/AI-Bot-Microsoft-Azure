import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
import openai
from dotenv import load_dotenv
import json

print(">>> bot.py стартує", flush=True)

# Завантаження ключів
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
openai.api_key = OPENAI_API_KEY

print("TELEGRAM_TOKEN:", TELEGRAM_TOKEN)
print("OPENAI_API_KEY:", "OK" if OPENAI_API_KEY else "NOT FOUND")

# Логування
logging.basicConfig(level=logging.INFO)

# Завантаження FAQ
with open("faq.json", "r", encoding="utf-8") as f:
    faq_data = json.load(f)

# Пошук у FAQ
def get_faq_answer(question):
    for item in faq_data:
        if question.lower() in item["question"].lower():
            links_text = "\n\nКорисні посилання:\n" + "\n".join(item.get("links", []))
            return item["answer_hint"] + links_text
    return None

# Обробка повідомлень
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    answer = get_faq_answer(user_text)

    if not answer:
        try:
            response = openai.Completion.create(
                model="text-davinci-003",
                prompt=f"Answer this question in a friendly and professional tone: {user_text}",
                max_tokens=150
            )
            answer = response.choices[0].text.strip()
        except Exception as e:
            answer = "Вибачте, сталася помилка при генерації відповіді."

    await update.message.reply_text(answer)

# Запуск бота
if __name__ == "__main__":
    if not TELEGRAM_TOKEN or not OPENAI_API_KEY:
        logging.error("Відсутні ключі в .env")
        exit(1)

    print("Ініціалізація бота...")
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Бот запущено. Очікування повідомлень...")

    app.run_polling(stop_signals=None)
