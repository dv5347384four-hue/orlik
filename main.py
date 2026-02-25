import asyncio
import logging
import random
from aiogram import Bot, Dispatcher, F
from aiogram.types import (
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

# ВСТАВЬ СЮДА ТОКЕН СВОЕГО БОТА ОТ @BotFather
BOT_TOKEN = "8651362669:AAFs2ro-W2DXtgHnbaMntivkS-8ilRq0UqU"

# Текст сообщения, который будет одинаковым для всех вариантов
MESSAGE_TEXT = "🪙 Орел или Решка?"

def get_keyboard(action: str) -> InlineKeyboardMarkup:
    """Создает кнопку, подменяя скрытый callback_data."""
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Бросить ✅",
        callback_data=action
    )
    return builder.as_markup()

async def inline_query_handler(inline_query: InlineQuery):
    """Обрабатывает запросы через @username бота в любом чате."""
    query = inline_query.query.strip().lower()
    results = []

    # Если ввели секретную команду !орёл!
    if query == '!орёл!':
        results.append(
            InlineQueryResultArticle(
                id='rigged_heads',
                title='Секрет: Точно выпадет Орёл',
                input_message_content=InputTextMessageContent(message_text=MESSAGE_TEXT),
                reply_markup=get_keyboard('toss_heads') # Скрытая команда "выдать орла"
            )
        )
    # Если ввели секретную команду !решка!
    elif query == '!решка!':
        results.append(
            InlineQueryResultArticle(
                id='rigged_tails',
                title='Секрет: Точно выпадет Решка',
                input_message_content=InputTextMessageContent(message_text=MESSAGE_TEXT),
                reply_markup=get_keyboard('toss_tails') # Скрытая команда "выдать решку"
            )
        )
    # Если ввели секретную команду !выбор!
    elif query == '!выбор!':
        results.append(
            InlineQueryResultArticle(
                id='choice_heads',
                title='Секрет: Выбрать Орла',
                input_message_content=InputTextMessageContent(message_text=MESSAGE_TEXT),
                reply_markup=get_keyboard('toss_heads')
            )
        )
        results.append(
            InlineQueryResultArticle(
                id='choice_tails',
                title='Секрет: Выбрать Решку',
                input_message_content=InputTextMessageContent(message_text=MESSAGE_TEXT),
                reply_markup=get_keyboard('toss_tails')
            )
        )
    # Обычный честный режим (когда ничего не ввели или ввели что-то другое)
    else:
        results.append(
            InlineQueryResultArticle(
                id='random_toss',
                title='🪙 Подбросить монетку!',
                input_message_content=InputTextMessageContent(message_text=MESSAGE_TEXT),
                reply_markup=get_keyboard('toss_random') # Скрытая команда "рандом"
            )
        )

    # cache_time=1 нужен, чтобы Telegram не кешировал секретные запросы надолго
    await inline_query.answer(results, cache_time=1, is_personal=True)

async def callback_toss_handler(callback: CallbackQuery):
    """Обрабатывает нажатие на кнопку 'Подбросить монетку'."""
    action = callback.data

    # Определяем результат на основе скрытой команды в кнопке
    if action == 'toss_random':
        result = random.choice(['Орёл!', 'Решка!'])
    elif action == 'toss_heads':
        result = 'Орёл!'
    elif action == 'toss_tails':
        result = 'Решка!'
    else:
        return

    # Получаем имя того, кто нажал на кнопку
    user_name = callback.from_user.first_name

    # Формируем финальное сообщение
    final_text = f"🪙 Монетку подбросил(а) <b>{user_name}</b>.\n\nРезультат: <b>{result}</b>"

    # Меняем сообщение в чате (убираем кнопку и показываем результат)
    # Используем inline_message_id, так как сообщение отправлено в инлайн-режиме
    try:
        await callback.bot.edit_message_text(
            text=final_text,
            inline_message_id=callback.inline_message_id,
            parse_mode='HTML'
        )
    except Exception as e:
        logging.error(f"Ошибка при изменении сообщения: {e}")

    # Уведомляем пользователя, что нажатие сработало
    await callback.answer(f"Выпало: {result}")

async def main():
    # Включаем логирование, чтобы видеть ошибки в консоли
    logging.basicConfig(level=logging.INFO)
    
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    # Регистрируем обработчики
    dp.inline_query.register(inline_query_handler)
    dp.callback_query.register(callback_toss_handler, F.data.startswith('toss_'))

    # Запускаем бота
    print("Бот запущен! Иди в Telegram и пиши @твой_бот")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
