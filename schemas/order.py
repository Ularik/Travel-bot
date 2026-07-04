from pydantic import BaseModel, ConfigDict, Field


class OrderSchema(BaseModel):
    tourSetId: str
    clientName: str
    clientPhone: str