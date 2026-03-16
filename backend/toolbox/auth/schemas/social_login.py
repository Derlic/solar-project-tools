from datetime import datetime
from pydantic import BaseModel, ConfigDict


class SocialLoginBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    provider: str
    provider_user_id: str


class SocialLoginCreate(SocialLoginBase):
    user_id: int


class SocialLoginUpdate(BaseModel):
    provider_user_id: str | None = None


class SocialLoginResponse(SocialLoginBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime


# DTO for repository
class SocialLoginDTO(SocialLoginResponse):
    pass
