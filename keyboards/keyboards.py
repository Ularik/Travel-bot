from aiogram.types import KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup


def get_tours_keyboard(page: int, index: int, total_in_page: int, total_pages: int,
                       tour_id: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()

    # Расчет логики для кнопки "Назад"
    if index > 0:
        kb.button(text="⬅️", callback_data=f"tour:{page}:{index - 1}")
    elif page > 1:
        kb.button(text="⬅️", callback_data=f"tour:{page - 1}:9")
    else:
        kb.button(text="❌", callback_data="empty")

    kb.button(text=f"Стр. {page} | № {index + 1}", callback_data="empty")

    # Расчет логики для кнопки "Вперед"
    if index < total_in_page - 1:
        kb.button(text="➡️", callback_data=f"tour:{page}:{index + 1}")
    elif page < total_pages:
        kb.button(text="➡️", callback_data=f"tour:{page + 1}:0")
    else:
        kb.button(text="❌", callback_data="empty")

    # Кнопка действия под стрелочками
    kb.button(text="🎒 Хочу поехать!", callback_data=f"book:{tour_id}")

    kb.adjust(3, 1)  # 3 кнопки в первом ряду, 1 — во втором
    return kb.as_markup()


# ------- Создаём клавиатуру через ReplyKeyboardBuilder -------
# Создаём кнопку получения туров
get_tours_button = KeyboardButton(text="Получить список туров")

# Инициализируем билдер для клавиатуры с кнопкой "Получить список туров"
builder = ReplyKeyboardBuilder()

# Добавляем кнопки в билдер с аргументом width=2
builder.row(get_tours_button, width=2)

# Создаём клавиатуру с кнопкой
fetch_tours_keyboard: ReplyKeyboardMarkup = builder.as_markup(
    one_time_keyboard=True, resize_keyboard=True
)

