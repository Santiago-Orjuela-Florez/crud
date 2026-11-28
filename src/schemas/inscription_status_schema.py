from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class InscriptionStatusBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)


class InscriptionStatusCreate(InscriptionStatusBase):
    pass


class InscriptionStatusUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)


class InscriptionStatusResponse(InscriptionStatusBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
