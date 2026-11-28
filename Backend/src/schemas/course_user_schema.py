from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from Backend.src.schemas.course_schema import CourseResponse
from Backend.src.schemas.inscription_status_schema import InscriptionStatusResponse
from Backend.src.schemas.user_schema import UserResponse


class CourseUserBase(BaseModel):
    user_id: int = Field(..., gt=0)
    course_id: int = Field(..., gt=0)
    inscription_status_id: int = Field(..., gt=0)


class CourseUserCreate(CourseUserBase):
    pass


class CourseUserUpdate(BaseModel):
    user_id: int | None = Field(default=None, gt=0)
    course_id: int | None = Field(default=None, gt=0)
    inscription_status_id: int | None = Field(default=None, gt=0)


class CourseUserResponse(CourseUserBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CourseUserDetailResponse(CourseUserResponse):
    user: UserResponse | None = None
    course: CourseResponse | None = None
    inscription_status: InscriptionStatusResponse | None = None
