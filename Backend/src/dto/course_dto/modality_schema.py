from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ModalityBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)


class ModalityCreate(ModalityBase):
    pass


class ModalityUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)


class ModalityResponse(ModalityBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
