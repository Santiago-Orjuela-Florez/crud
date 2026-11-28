from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from Backend.src.models.ModelBase import ModelBase

if TYPE_CHECKING:
    from Backend.src.models.CourseModel import CourseModel
    from Backend.src.models.InscriptionStatusModel import InscriptionStatusModel
    from Backend.src.models.UserModel import UserModel


class CourseUserModel(ModelBase):
    __tablename__ = "user_course"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), nullable=False)
    inscription_status_id: Mapped[int] = mapped_column(
        ForeignKey("inscription_status.id"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        nullable=False,
    )

    user: Mapped["UserModel"] = relationship(back_populates="user_courses")
    course: Mapped["CourseModel"] = relationship(back_populates="user_courses")
    inscription_status: Mapped["InscriptionStatusModel"] = relationship(
        back_populates="user_courses"
    )
