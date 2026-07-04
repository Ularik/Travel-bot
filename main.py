import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.filters import Command, ChatMemberUpdatedFilter, KICKED
from aiogram.types import Message, ChatMemberUpdated

from api.session_api import get_session
from config.config import settings
from handlers.tours import router as router_tours
from keyboards.keyboards import fetch_tours_keyboard
from keyboards.main_menu_Commands import main_menu_commands
from aiogram.fsm.storage.redis import RedisStorage # Импортируем хранилище
from init import redis_manager


# Хэндлер на команду /start
async def cmd_start(message: Message):
    await message.answer(
        f"Привет, {message.from_user.full_name}! Хочешь получить список актуальных туров?.",
        reply_markup=fetch_tours_keyboard
    )


# Хэндлер на команду /help
async def cmd_help(message: Message):
    await message.answer("Я пока умею только повторять твои сообщения.")


async def process_user_blocked_bot(event: ChatMemberUpdated):
    print(f'Пользователь {event.from_user.id} заблокировал бота')


# Главная функция, которая запускает бота (Polling)
async def main():
    logging.basicConfig(level=logging.INFO)

    await redis_manager.connect()
    storage = RedisStorage(redis_manager.redis)
    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher(storage=storage)

    await bot.set_my_commands(main_menu_commands)
    # Регистрируем хэндлеры
    dp.message.register(cmd_start, Command(commands='start'))
    dp.message.register(cmd_help, Command(commands='help'))
    dp.my_chat_member.register(
        process_user_blocked_bot,
        ChatMemberUpdatedFilter(member_status_changed=KICKED)
    )

    # Подключаем роутеры
    dp.include_router(router_tours)

    print("Бот запущен и готов к работе!")
    async with get_session() as session:
        dp["session"] = session

        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
