from __future__ import annotations
from typing import TYPE_CHECKING
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from toolbox.core.db import BaseModel

if TYPE_CHECKING:
    from toolbox.auth.models.user import User


class SocialLogin(BaseModel):
    __tablename__ = "auth_social_logins"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("auth_users.id"), nullable=False)
    provider: Mapped[str] = mapped_column(String(50), nullable=False)
    provider_user_id: Mapped[str] = mapped_column(
        String(100), nullable=False, unique=True
    )

    user: Mapped[User] = relationship(back_populates="social_logins")

    def __repr__(self) -> str:
        return f"<SocialLogin(provider={self.provider}, provider_user_id={self.provider_user_id})>"
