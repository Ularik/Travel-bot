from aiogram.fsm.state import StatesGroup, State


class ToursState(StatesGroup):
    viewing = State()

class BookingForm(StatesGroup):
    name = State()
    phone = State()