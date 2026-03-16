from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from toolbox.auth.models.oauth_provider import OAuthProviderStatus


class OAuthProviderBase(BaseModel):
    model_config = ConfigDict(use_enum_values=True, from_attributes=True)

    name: str = Field(min_length=1, max_length=100)
    client_id: str = Field(min_length=1, max_length=256)
    client_secret: str = Field(min_length=1, max_length=256)
    is_custom: bool = False
    authorize_url: str = Field(min_length=1, max_length=256)
    access_token_url: str = Field(min_length=1, max_length=256)
    user_info_url: str = Field(min_length=1, max_length=256)
    base_url: str = Field(min_length=1, max_length=512)
    scope: str | None = Field(default="email", max_length=256)
    redirect_uri: str = Field(min_length=1, max_length=256)
    status_id: OAuthProviderStatus = OAuthProviderStatus.ACTIVE


# Create Request


class OAuthProviderCreate(OAuthProviderBase):
    pass


# Update Request


class OAuthProviderUpdate(BaseModel):
    model_config = ConfigDict(use_enum_values=True, from_attributes=True)

    name: str | None = Field(None, max_length=100)
    client_id: str | None = Field(None, max_length=256)
    client_secret: str | None = Field(None, max_length=256)
    is_custom: bool | None = None
    authorize_url: str | None = Field(None, max_length=256)
    access_token_url: str | None = Field(None, max_length=256)
    user_info_url: str | None = Field(None, max_length=256)
    base_url: str | None = Field(None, max_length=512)
    scope: str | None = Field(None, max_length=256)
    redirect_uri: str | None = Field(None, max_length=256)
    status_id: OAuthProviderStatus | None = None


# Response


class OAuthProviderResponse(OAuthProviderBase):
    id: int


# DTOs for Repository


class OAuthProviderDTO(OAuthProviderBase):
    id: int
    created_at: datetime
    updated_at: datetime
