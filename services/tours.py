from services.base import BaseService
from api.travel import TravelStudioApi
from typing import Optional, Dict, Any
from aiogram.fsm.context import FSMContext
from state_groups.tour_state import ToursState
from schemas.order import OrderSchema
from config.config import settings


class TourService(BaseService):

    def __init__(self, session):
        self.api = TravelStudioApi(session)

    async def get_initial_tours_page(self, state: FSMContext) -> tuple[
        Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
        """
        Запрашивает туры, сохраняет их в стейт и возвращает (первый_тур, мета_данные)
        """
        # 1. Запрос к API
        tours_data = await self.api.get_tours(page=1, limit=10)
        tours_data = tours_data.model_dump(by_alias=True)

        tours = tours_data.get('tours', [])
        meta = tours_data.get('meta', {})

        if not tours:
            return None, None

        # 2. Установка стейта (сервис сам знает, как сохранить свои данные)
        await state.set_state(ToursState.viewing)
        await state.set_data(tours_data)

        tour = tours[0]
        image = f'{settings.API_HOST}tours/image/{tour['images'][0]}'
        tour['image'] = image
        return tour, meta

    async def post_order_tour(self, data: OrderSchema):
        await self.api.post_order(data=data)