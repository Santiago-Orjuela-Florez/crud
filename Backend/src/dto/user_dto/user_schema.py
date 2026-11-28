from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from Backend.src.dto.user_dto.role_schema import RoleResponse


class UserBase(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=255)
    last_name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=50)
    role_id: int = Field(..., gt=0)


class UserCreate(UserBase):
    password: str =  Field(..., min_length=8, max_length=255)

class UserUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=255)
    last_name: str | None = Field(default=None, min_length=1, max_length=255)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=50)
    verified_email_at: datetime | None = None
    role_id: int | None = Field(default=None, gt=0)


class UserResponse(UserBase):
    id: int
    verified_email_at: datetime | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserDetailResponse(UserResponse):
    role: RoleResponse | None = None
