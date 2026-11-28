from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from Backend.src.dto.course_dto.modality_schema import ModalityResponse


class CourseTeacherSummary(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str

    model_config = ConfigDict(from_attributes=True)


class CourseBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    modality_id: int = Field(..., gt=0)
    teacher_id: int | None = Field(default=None, gt=0)
    duration: int = Field(..., gt=0)
    quota: int = Field(..., gt=0)


class CourseCreate(CourseBase):
    pass


class CourseUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    modality_id: int | None = Field(default=None, gt=0)
    teacher_id: int | None = Field(default=None, gt=0)
    duration: int | None = Field(default=None, gt=0)
    quota: int | None = Field(default=None, gt=0)


class CourseResponse(CourseBase):
    id: int
    teacher: CourseTeacherSummary | None = None
    enrolled_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CourseDetailResponse(CourseResponse):
    modality: ModalityResponse | None = None
