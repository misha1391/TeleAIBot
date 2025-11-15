import json
import logging  # Вывод отчетов о работе Бота (Ошибки, добавление и удаление книг м тд ..)
from datetime import datetime  # Дата и время для уведомлений и логов
from pathlib import Path  # для того чтобы найти папку data с данными для программы
import random
import lmstudio

from telegram import Update, \
    ReplyKeyboardMarkup  # Подключаем Update - Ловит все действия пользователей в чатах. Второе для создания кнопок
from telegram.ext import (
    Application,  # Основной класс для работы бота. Запускает бота.
    CommandHandler,  # Ловит команды по типу /start
    ContextTypes,  # Для определения типа сообщения текст/команда/фото/видео/ответ
    MessageHandler,  # Если не команда текст
    filters,
    ConversationHandler
)

from config import BOT_TOKEN

CHOOSE_MODEL = 0

model = lmstudio.llm("qwen/qwen3-4b-2507")

# Настройка логирования (вывод отчета в консоль)
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)  # Запуск логирования

# /start
async def start(update: Update,
                context: ContextTypes.DEFAULT_TYPE):  # context помогает нам хранить информацию о боте и пользователе + помогает Pycharm Давать подсказет
    await update.message.reply_text(  # Отправка сообщения пользователю
        "Добро пожаловать в ИИ бот!\nВведите запрос:",
    )

# /allModels
async def allModels(update: Update, context: ContextTypes.DEFAULT_TYPE):
    models = lmstudio.list_loaded_models()
    text = "Все доступные модели:\n" + "\n".join(str(i) + " - " + m.identifier for i, m in enumerate(models))

    await update.message.reply_text(text)

# /choseModel
async def chooseModelStart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Введите id модели из следующего списка для выбора:\n")
    await allModels(update, context)
    return CHOOSE_MODEL
async def chooseModelReceive(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choosenId = int(update.message.text.strip())
    models = lmstudio.list_loaded_models()

    model = lmstudio.llm(models[choosenId].identifier)
    await update.message.reply_text("Выбранная модель: " + str(model.identifier))

async def AIAnswer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    result = model.respond(update.message.text)
    await update.message.reply_text(result.content.strip())
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    return await AIAnswer(update, context)

# Основная функция
if __name__ == "__main__":
    application = Application.builder().token(BOT_TOKEN).build()  # Инициализируем Бота (Создаем)

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("allModels", allModels))
    application.add_handler(ConversationHandler(
        entry_points=[CommandHandler("choseModel", chooseModelStart)],
        states={
            CHOOSE_MODEL: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, chooseModelReceive)
            ]
        },
        fallbacks=[]
    ))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # logger.info("Бот запущен с кнопками и функцией 'Мои прочитанные'...")
    application.run_polling()  # Запускаем Бота