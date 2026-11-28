from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from Backend.src.models.ModelBase import ModelBase

if TYPE_CHECKING:
    from Backend.src.models.CourseUserModel import CourseUserModel
    from Backend.src.models.ModalityModel import ModalityModel
    from Backend.src.models.UserModel import UserModel


class CourseModel(ModelBase):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    modality_id: Mapped[int] = mapped_column(
        ForeignKey("modalities.id"), nullable=False
    )
    teacher_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    duration: Mapped[int] = mapped_column(Integer, nullable=False)
    quota: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        nullable=False,
    )

    modality: Mapped["ModalityModel"] = relationship(back_populates="courses")
    teacher: Mapped["UserModel | None"] = relationship(
        back_populates="taught_courses", foreign_keys=[teacher_id]
    )
    user_courses: Mapped[list["CourseUserModel"]] = relationship(
        back_populates="course"
    )
