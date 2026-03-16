from __future__ import annotations
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from toolbox.core.db import BaseModel, SoftDeleteMixin

if TYPE_CHECKING:
    from toolbox.auth.models.refresh_token import RefreshToken


class UserStatus(Enum):
    ACTIVE = 1
    INACTIVE = 2


class User(BaseModel, SoftDeleteMixin):
    __tablename__ = "auth_users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(64), index=True, unique=True)
    email: Mapped[str] = mapped_column(String(120), index=True, unique=True)
    password_hash: Mapped[str | None] = mapped_column(String(256))
    status_id: Mapped[int] = mapped_column(
        SmallInteger(), index=True, default=UserStatus.ACTIVE.value
    )
    provider_status: Mapped[str] = mapped_column(
        String(64), nullable=False, default="local"
    )

    refresh_tokens: Mapped[list["RefreshToken"]] = relationship(back_populates="user")

    def is_active(self) -> bool:
        return self.status_id == UserStatus.ACTIVE.value

    def is_social_login(self) -> bool:
        return self.provider_status != "local"
