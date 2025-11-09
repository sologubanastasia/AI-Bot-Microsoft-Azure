# Тестове завдання: FAQ AI-Bot для консультацій по Microsoft Azure

## Мета
Розробити ШІ-бота (наприклад, у Telegram), який відповідає на запитання користувачів про продукти Microsoft Azure, використовуючи AI-модель, локальну базу знань (JSON FAQ) та референси (корисні посилання).

## Інструкція для запуску

1. Клонувати репозиторій:
## bash
1) git clone https://github.com/sologubanastasia/AI-Bot-Microsoft-Azure.git
2) cd AI-Bot-Microsoft-Azure
3) venv\Scripts\Activate.ps1    
4) python bot.py       ## для запуску
5) diactivate          ## для вимкнення

! Для запуску бота потрібно створити власний `.env` файл з вашим токеном Telegram та ключем AI.
  Приклад `.env` файлу:
TELEGRAM_TOKEN=....
OPENAI_API_KEY=....
