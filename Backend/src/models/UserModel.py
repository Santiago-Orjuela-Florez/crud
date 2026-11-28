from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from Backend.src.models.ModelBase import ModelBase

if TYPE_CHECKING:
    from Backend.src.models.CourseModel import CourseModel
    from Backend.src.models.CourseUserModel import CourseUserModel
    from Backend.src.models.RoleModel import RoleModel


class UserModel(ModelBase):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(255), nullable=False)
    last_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    verified_email_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        nullable=False,
    )

    role: Mapped["RoleModel"] = relationship(back_populates="users")
    taught_courses: Mapped[list["CourseModel"]] = relationship(
        back_populates="teacher", foreign_keys="CourseModel.teacher_id"
    )
    user_courses: Mapped[list["CourseUserModel"]] = relationship(back_populates="user")
