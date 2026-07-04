from aiohttp import ClientSession
from schemas.tours import TourApiResponse
from schemas.order import OrderSchema
import json
class TravelStudioApi:

    def __init__(self, client: ClientSession):
        self.session = client

    async def get_tours(self, page: int = 1, limit: int = 10) -> TourApiResponse:
        print(f"Полный URL: {self.session._base_url}{'tours/'}")
        result = await self.session.get('tours/', params={
            'page': page,
            'limit': limit
        }, timeout=5)
        json_data = await result.json()

        return TourApiResponse.model_validate(json_data)

    async def image_streaming(self, img_path: str):
        result = await self.session.get(f'tours/image/{img_path}')

    async def post_order(self, data: OrderSchema):
        result = await self.session.post('orders/', json=data.model_dump())
        print(result.status)