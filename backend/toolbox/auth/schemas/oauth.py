from typing import Any
from pydantic import BaseModel, HttpUrl


class OAuthInitiateRequest(BaseModel):
    provider: str
    redirect_url: str | None = None


class OAuthInitiateResponse(BaseModel):
    authorization_url: HttpUrl
    state: str


class OAuthCallbackRequest(BaseModel):
    provider: str
    code: str
    state: str


class OAuthUserInfo(BaseModel):
    id: str
    email: str | None = None
    username: str | None = None
    name: str | None = None
    avatar_url: str | None = None
    raw_data: dict[str, Any]


class OAuthLoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: dict[str, Any]
    is_new_user: bool = False
