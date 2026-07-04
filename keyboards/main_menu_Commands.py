from aiogram.types import BotCommand

main_menu_commands = [
    BotCommand(command='/help',
               description='Справка по работе бота'),
    BotCommand(command='/support',
               description='Поддержка'),
    BotCommand(command='/contacts',
               description='Другие способы связи'),
    BotCommand(command='/tours',
               description='Туры')
]