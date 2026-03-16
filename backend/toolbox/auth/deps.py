from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from toolbox.auth.exceptions import InvalidInput
from toolbox.auth.gateway import AuthGateway as AuthGatewayClass
from toolbox.auth.gateway import AuthGatewayInterface
from toolbox.auth.models.user import User
from toolbox.auth.schemas.user import UserDTO
from toolbox.auth.services.auth import AuthService as AuthServiceClass
from toolbox.auth.services.oauth import OAuthService as OAuthServiceClass
from toolbox.auth.services.oauth_provider import OAuthProviderService as OAuthProviderServiceClass
from toolbox.auth.services.user import UserService as UserServiceClass
from toolbox.core.config import app_config
from toolbox.core.db import get_session
from toolbox.core.services.cache import CacheServiceInterface, get_cache_service
from toolbox.core.services.events import EventsServiceInterface, get_events_service
from toolbox.core.services.mail import MailServiceInterface, get_mail_service

reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl=f"{app_config.API_V1_STR}/auth/access-token"
)


async def get_auth_service(
    db: Annotated[AsyncSession, Depends(get_session)],
    mail: Annotated[MailServiceInterface, Depends(get_mail_service)],
    events: Annotated[EventsServiceInterface, Depends(get_events_service)],
) -> AuthServiceClass:
    return AuthServiceClass(db=db, mail=mail, events=events)


async def get_user_service(
    db: Annotated[AsyncSession, Depends(get_session)],
    events: Annotated[EventsServiceInterface, Depends(get_events_service)],
) -> UserServiceClass:
    return UserServiceClass(db=db, events=events)


async def get_oauth_service(
    db: Annotated[AsyncSession, Depends(get_session)],
    cache: Annotated[CacheServiceInterface, Depends(get_cache_service)],
    events: Annotated[EventsServiceInterface, Depends(get_events_service)],
) -> OAuthServiceClass:
    return OAuthServiceClass(db=db, cache=cache, events=events)


async def get_oauth_provider_service(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> OAuthProviderServiceClass:
    return OAuthProviderServiceClass(db=db)


async def get_gateway(
    user_service: Annotated[UserServiceClass, Depends(get_user_service)],
) -> AuthGatewayInterface:
    return AuthGatewayClass(user_service=user_service)


class CurrentUserGetter:
    def __init__(self, schema: type[BaseModel] | None = None):
        self._schema = schema

    async def __call__(
        self,
        auth_service: Annotated[AuthServiceClass, Depends(get_auth_service)],
        token: Annotated[str, Depends(reusable_oauth2)],
    ) -> User | BaseModel:
        try:
            user = await auth_service.get_user_by_access_token(token)
        except InvalidInput:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return self._schema(**user.to_dict()) if self._schema else user


class ActiveUserGetter:
    def __init__(self, schema: type[BaseModel] | None = None):
        self._schema = schema

    async def __call__(
        self, user: Annotated[User, Depends(CurrentUserGetter())]
    ) -> User | BaseModel:
        if not user.is_active():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalidate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return self._schema(**user.to_dict()) if self._schema else user


# Type aliases for dependency injection
AuthService = Annotated[AuthServiceClass, Depends(get_auth_service)]
UserService = Annotated[UserServiceClass, Depends(get_user_service)]
OAuthService = Annotated[OAuthServiceClass, Depends(get_oauth_service)]
OAuthProviderService = Annotated[OAuthProviderServiceClass, Depends(get_oauth_provider_service)]
CurrentUserModel = Annotated[User, Depends(CurrentUserGetter())]
ActiveUserModel = Annotated[User, Depends(ActiveUserGetter())]

# External dependencies (backward compatibility)
DBSession = Annotated[AsyncSession, Depends(get_session)]
MailService = Annotated[MailServiceInterface, Depends(get_mail_service)]
CacheService = Annotated[CacheServiceInterface, Depends(get_cache_service)]
EventsService = Annotated[EventsServiceInterface, Depends(get_events_service)]

# External exports
CurrentUser = Annotated[User, Depends(CurrentUserGetter(UserDTO))]
ActiveUser = Annotated[User, Depends(ActiveUserGetter(UserDTO))]
AuthGateway = Annotated[AuthGatewayInterface, Depends(get_gateway)]
