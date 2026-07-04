from pydantic import BaseModel, ConfigDict, Field


class Meta(BaseModel):
    total: int
    page: int
    limit: int
    totalPages: int
    model_config = ConfigDict(from_attributes=True, extra='ignore')


class TourCategorySchema(BaseModel):
  id: str = Field(alias='_id')
  title: str
  model_config = ConfigDict(from_attributes=True, extra='ignore')


class TourSchema(BaseModel):
    id: str = Field(alias='_id')
    title: str = None
    countryCode: str
    description: str = None
    images: list[str]
    category: TourCategorySchema = None
    baseAdvantages: list[str] = None
    rating: float
    ratingCount: int
    isPublished: bool
    createdAt: str = None
    isHot: bool
    minPrice: int | None = None
    hotelLocation: str | None = None
    nextStartDate: str | None = None
    durationDays: int | None = None
    model_config = ConfigDict(from_attributes=True, extra='ignore')


class TourApiResponse(BaseModel):
    tours: list[TourSchema]
    meta: Meta
    model_config = ConfigDict(from_attributes=True, extra='ignore')