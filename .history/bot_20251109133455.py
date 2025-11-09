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

# Шукає відповідь на питання у локальному FAQ.
def get_faq_answer(question: str) -> str | None:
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
    
#async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text.strip()
    
    # Пошук питання у JSON
    faq_item = next((item for item in faq_data if user_text.lower() in item["question"].lower()), None)
    
    if faq_item:
        # Формуємо відповідь для користувача
        answer_parts = [faq_item.get("answer_hint", "")]
        
        # ⚠️ Не додаємо 'context' у відповідь — це внутрішня підказка для AI
        # context_text = faq_item.get("context")  ← не використовуємо тут

        # Додаємо приклади, якщо вони є
        examples = faq_item.get("examples", [])
        if examples:
            examples_text = "\n\nПриклади:\n" + "\n".join(f"- {ex}" for ex in examples)
            answer_parts.append(examples_text)
        
        answer = "\n".join(answer_parts)
    else:
        answer = "Вибачте, я не знайшов точної відповіді на ваше питання."

    # Додаємо корисні посилання Azure
    links_text = "\n\nКорисні посилання по Azure:\n" + "\n".join(
        f"- {link['title']}: {link['url']}" for link in AZURE_LINKS
    )

    await update.message.reply_text(answer + links_text)
