from enum import Enum

from sqlalchemy import SmallInteger, String, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from toolbox.core.db import BaseModel
from toolbox.core.db.base_model import SoftDeleteMixin


class OAuthProviderStatus(Enum):
    ACTIVE = 1
    INACTIVE = 2


class OAuthProvider(BaseModel, SoftDeleteMixin):
    __tablename__ = "auth_oauth_providers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(
        String(100), nullable=False, unique=True, index=True
    )
    client_id: Mapped[str] = mapped_column(String(256), nullable=False)
    client_secret: Mapped[str] = mapped_column(String(256), nullable=False)
    is_custom: Mapped[bool] = mapped_column(Boolean(), default=False)
    authorize_url: Mapped[str] = mapped_column(String(256), nullable=False)
    access_token_url: Mapped[str] = mapped_column(String(256), nullable=False)
    user_info_url: Mapped[str] = mapped_column(String(256), nullable=False)
    base_url: Mapped[str] = mapped_column(String(512), nullable=False)
    scope: Mapped[str] = mapped_column(String(256), nullable=True, default="email")
    redirect_uri: Mapped[str] = mapped_column(String(256), nullable=False)
    status_id: Mapped[int] = mapped_column(
        SmallInteger(), index=True, default=OAuthProviderStatus.ACTIVE.value
    )

    def is_active(self) -> bool:
        return self.status_id == OAuthProviderStatus.ACTIVE.value
