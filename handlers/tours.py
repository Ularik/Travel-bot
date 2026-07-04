from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.types import Message, CallbackQuery
from handlers.dep import SessionDep
from api.travel import TravelStudioApi

from keyboards.keyboards import get_tours_keyboard
from schemas.order import OrderSchema
from utils.format_text import format_tour_text

from aiogram.fsm.context import FSMContext
from state_groups.tour_state import ToursState, BookingForm
from services.tours import TourService
from constants import default_photo

router = Router()


async def send_or_edit_tour(target: Message | CallbackQuery, session: SessionDep, page: int, index: int):
    """Универсальная функция для запроса к API и отрисовки тура"""
    # 1. Делаем запрос к API с нужной страницей
    data = await TravelStudioApi(session).get_tours(page=page)

    tours = data.get('tours', [])
    meta = data.get('meta', {})

    if not tours:
        text = "К сожалению, туры не найдены 😔"
        if isinstance(target, Message):
            await target.answer(text)
        else:
            await target.message.edit_text(text)
        return

    # Корректируем индекс на случай непредвиденных ситуаций
    if index >= len(tours):
        index = len(tours) - 1

    tour = tours[index]

    # 2. Форматируем текст и генерируем клавиатуру
    text = format_tour_text(tour)
    reply_markup = get_tours_keyboard(
        page=page,
        index=index,
        total_in_page=len(tours),
        total_pages=meta.get('totalPages', 1),
        tour_id=tour['_id']
    )

    # 3. Отправляем новое сообщение или редактируем старое
    if isinstance(target, Message):
        await target.answer(text, parse_mode="HTML", reply_markup=reply_markup)
    else:
        # Проверяем, изменился ли текст, чтобы избежать BadRequest от Telegram (если контент совпадает)
        if target.message.text != text or target.message.reply_markup != reply_markup:
            await target.message.edit_text(text, parse_mode="HTML", reply_markup=reply_markup)


@router.message(Command('tours'))
@router.message(F.text == 'Получить список туров')
async def process_start_command(message: Message, session: SessionDep, state: FSMContext):
    tour, meta = await TourService(session).get_initial_tours_page(state)

    if not tour:
        await message.answer('К сожалению, туры не найдены 😔')
        return

    text = format_tour_text(tour)
    reply_markup = get_tours_keyboard(
        page=meta['page'],
        index=0,
        total_in_page=10,  # Или динамически из len(tours), если прокинуть из сервиса
        total_pages=meta.get('totalPages', 1),
        tour_id=tour['_id']
    )

    await message.answer_photo(photo=tour['image'], caption=text, parse_mode='HTML', reply_markup=reply_markup)


@router.callback_query(F.data.startswith('tour:'), StateFilter(ToursState.viewing))
async def process_tour_pagination(callback: CallbackQuery, state: FSMContext):
    """Хэндлер переключения страниц туров"""
    # Разбираем callback_data (формат: tour:page:index)
    _, page, index = callback.data.split(':')
    page = int(page)
    index = int(index)

    tours_data = await state.get_data()
    tours = tours_data['tours']
    meta = tours_data['meta']
    tour = tours[index]

    text = format_tour_text(tour)
    reply_markup = get_tours_keyboard(
        page=page,
        index=index,
        total_in_page=len(tours),
        total_pages=meta.get('totalPages', 1),
        tour_id=tour['_id']
    )

    await callback.message.edit_caption(caption=text, parse_mode="HTML", reply_markup=reply_markup)
    await callback.answer()


@router.callback_query(F.data == 'empty')
async def process_empty_callback(callback: CallbackQuery):
    """Заглушка для неактивных кнопок, чтобы убрать часики на кнопке"""
    await callback.answer()


@router.callback_query(F.data.startswith('book:'))
async def process_booking(callback: CallbackQuery, state: FSMContext):
    tour_id = callback.data.split(':')[1]
    current_state = await state.get_state()
    if current_state is None:
        await callback.answer("⚠️ Сообщение устарело", show_alert=True)
        await callback.message.edit_reply_markup(reply_markup=None)
        return

    await state.update_data(tour_id=tour_id)
    await state.set_state(BookingForm.name)
    await callback.answer()
    await callback.message.answer("📝 Оформление заявки\n\nВведите ваше имя:")


@router.message(BookingForm.name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(BookingForm.phone)
    await message.answer("📞 Введите ваш номер телефона:")


@router.message(BookingForm.phone)
async def process_phone(message: Message, session: SessionDep, state: FSMContext):
    data = await state.get_data()
    await state.clear()

    order_data = OrderSchema(tourSetId=data['tour_id'], clientPhone=message.text, clientName=data['name'])

    await TourService(session).post_order_tour(data=order_data)
    await message.answer(
        f"✅ Заявка принята!\n\n"
        f"👤 Имя: {data['name']}\n"
        f"📞 Телефон: {message.text}\n"
        f"🗺 Тур ID: {data['tour_id']}"
    )