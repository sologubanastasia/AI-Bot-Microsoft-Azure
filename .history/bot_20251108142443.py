import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
import openai
from dotenv import load_dotenv
import json

# Завантаження токенів з .env файлу
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
openai.api_key = OPENAI_API_KEY

# Перевірка наявності токенів
if not TELEGRAM_TOKEN or not OPENAI_API_KEY:
    raise ValueError("Відсутні TELEGRAM_TOKEN або OPENAI_API_KEY у .env")

logging.basicConfig(level=logging.INFO)

with open("faq.json", "r", encoding="utf-8") as f:
    faq_data = json.load(f)

with open("azure_links.json", "r", encoding="utf-8") as f:
    AZURE_LINKS = json.load(f)

def get_faq_answer(question: str) -> str | None:
    for item in faq_data:
        if question.lower() in item["question"].lower():
            links_text = ""
            if item.get("links"):
                links_text = "\n\nКорисні посилання:\n" + "\n".join(item["links"])
            return item["answer_hint"] + links_text
    return None

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text.strip()
    answer = get_faq_answer(user_text)

    if answer:
        await update.message.reply_text(answer)
        return

    try:
        response = openai.Completion.create(
            model="text-davinci-003",
            prompt=(
                f"Ввічливо та професійно відповідай на питання користувача: {user_text}. "
                "Якщо точної інформації немає, повідом про це ввічливо. "
                "Відповідь повинна бути зрозумілою, короткою і правдивою."
            ),
            max_tokens=150
        )
        answer = response.choices[0].text.strip()
    except Exception as e:
        logging.error(f"Помилка OpenAI: {e}")
        answer = "Вибачте, сталася помилка при генерації відповіді."

    links_text = "\n\nВибачте, я не зміг знайти точну відповідь. Ось корисні посилання по Azure:\n" + \
                 "\n".join(f"- {link['title']}: {link['url']}" for link in AZURE_LINKS)
    
    await update.message.reply_text(answer + links_text)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
