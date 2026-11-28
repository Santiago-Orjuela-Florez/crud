from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from Backend.src.models.ModelBase import ModelBase

if TYPE_CHECKING:
    from Backend.src.models.CourseUserModel import CourseUserModel


class InscriptionStatusModel(ModelBase):
    __tablename__ = "inscription_status"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        nullable=False,
    )

    user_courses: Mapped[list["CourseUserModel"]] = relationship(
        back_populates="inscription_status"
    )
