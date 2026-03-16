import secrets
from datetime import UTC, datetime, timedelta
from typing import Dict, Any

import rauth
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from toolbox.auth import security
from toolbox.auth.config import auth_config
from toolbox.auth.events import UserCreated
from toolbox.auth.exceptions import InvalidInput, ActionNotAllowed
from toolbox.auth.models.oauth_provider import OAuthProvider
from toolbox.auth.models.social_login import SocialLogin
from toolbox.auth.models.user import User
from toolbox.auth.repositories.oauth_provider import oauth_provider_repository
from toolbox.auth.repositories.refresh_token import refresh_token_repository
from toolbox.auth.repositories.social_login import social_login_repository
from toolbox.auth.repositories.user import user_repository
from toolbox.auth.schemas.oauth import OAuthUserInfo
from toolbox.auth.schemas.social_login import SocialLoginCreate
from toolbox.auth.schemas.token import RefreshTokenBase, TokenGroup
from toolbox.auth.schemas.user import UserCreate
from toolbox.core.services.events import EventsServiceInterface
from toolbox.core.services.cache import CacheServiceInterface


class OAuthService:
    # OAuth provider configurations
    PROVIDERS_CONFIG = {
        "github": {
            "authorize_url": "https://github.com/login/oauth/authorize",
            "access_token_url": "https://github.com/login/oauth/access_token",
            "user_info_url": "https://api.github.com/user",
            "base_url": "https://api.github.com/",
            "scope": "user:email",
        },
        "google": {
            "authorize_url": "https://accounts.google.com/o/oauth2/auth",
            "access_token_url": "https://oauth2.googleapis.com/token",
            "user_info_url": "https://www.googleapis.com/oauth2/v2/userinfo",
            "base_url": "https://www.googleapis.com/oauth2/v2/",
            "scope": "openid email profile",
        },
    }

    def __init__(
        self,
        db: AsyncSession,
        cache: CacheServiceInterface,
        events: EventsServiceInterface,
    ):
        self._db = db
        self._cache = cache
        self._events = events
        self._user_repository = user_repository
        self._oauth_provider_repository = oauth_provider_repository
        self._social_login_repository = social_login_repository
        self._refresh_token_repository = refresh_token_repository

    async def get_provider(self, name: str) -> OAuthProvider | None:
        provider = await self._oauth_provider_repository.get_by_name(
            self._db, name.lower()
        )
        if provider and provider.is_active():
            return provider
        return None

    async def initiate_oauth(
        self, provider_name: str, redirect_url: str | None = None
    ) -> tuple[str, str]:
        """Initiate OAuth flow and return authorization URL and state"""
        provider = await self.get_provider(provider_name.lower())
        if not provider:
            raise InvalidInput(f"OAuth provider '{provider_name}' not found or inactive")

        # Generate state for CSRF protection
        state = secrets.token_urlsafe(32)

        # Cache state for verification (expires in 10 minutes)
        await self._cache.set(
            f"oauth_state:{state}",
            {"provider": provider_name.lower(), "redirect_url": redirect_url},
            ttl=600
        )

        # Create OAuth service
        oauth_service = rauth.OAuth2Service(
            name=provider.name,
            client_id=provider.client_id,
            client_secret=provider.client_secret,
            authorize_url=provider.authorize_url,
            access_token_url=provider.access_token_url,
            base_url=provider.base_url,
        )

        # Generate authorization URL
        params = {
            "response_type": "code",
            "redirect_uri": provider.redirect_uri,
            "scope": provider.scope,
            "state": state,
        }

        authorization_url = oauth_service.get_authorize_url(**params)

        return authorization_url, state

    async def handle_callback(
        self, provider_name: str, code: str, state: str
    ) -> tuple[TokenGroup, User, bool]:
        """Handle OAuth callback and return tokens, user, and is_new_user flag"""
        # Verify state
        cached_state = await self._cache.get(f"oauth_state:{state}")
        if not cached_state or cached_state["provider"] != provider_name.lower():
            raise InvalidInput("Invalid or expired OAuth state")

        # Clean up state from cache
        await self._cache.delete(f"oauth_state:{state}")

        provider = await self.get_provider(provider_name.lower())
        if not provider:
            raise InvalidInput(f"OAuth provider '{provider_name}' not found or inactive")

        # Exchange code for access token
        access_token = await self._exchange_code_for_token(provider, code)

        # Get user info from provider
        user_info = await self._get_user_info(provider, access_token)

        # Find or create user
        user, is_new_user = await self._find_or_create_user(provider, user_info)

        # Generate app tokens
        tokens = await self._generate_tokens(user)

        return tokens, user, is_new_user

    async def _exchange_code_for_token(self, provider: OAuthProvider, code: str) -> str:
        """Exchange authorization code for access token"""
        oauth_service = rauth.OAuth2Service(
            name=provider.name,
            client_id=provider.client_id,
            client_secret=provider.client_secret,
            authorize_url=provider.authorize_url,
            access_token_url=provider.access_token_url,
            base_url=provider.base_url,
        )

        try:
            session = oauth_service.get_auth_session(
                data={
                    "code": code,
                    "grant_type": "authorization_code",
                    "redirect_uri": provider.redirect_uri,
                }
            )
            token = getattr(session, "access_token", None)
            if not token:
                raise InvalidInput("No access token returned from provider")
            return str(token)
        except Exception as e:
            raise InvalidInput(f"Failed to exchange code for access token: {str(e)}")

    async def _get_user_info(self, provider: OAuthProvider, access_token: str) -> OAuthUserInfo:
        """Get user information from OAuth provider"""
        oauth_service = rauth.OAuth2Service(
            name=provider.name,
            client_id=provider.client_id,
            client_secret=provider.client_secret,
            authorize_url=provider.authorize_url,
            access_token_url=provider.access_token_url,
            base_url=provider.base_url,
        )

        try:
            session = oauth_service.get_session(access_token)
            response = session.get(provider.user_info_url)
            response.raise_for_status()

            user_data = response.json()

            # Normalize user info based on provider
            return self._normalize_user_info(provider.name, user_data)
        except Exception as e:
            raise InvalidInput(f"Failed to get user info: {str(e)}")

    def _normalize_user_info(self, provider_name: str, raw_data: Dict[str, Any]) -> OAuthUserInfo:
        """Normalize user info from different providers"""
        if provider_name == "github":
            return OAuthUserInfo(
                id=str(raw_data.get("id", "")),
                email=raw_data.get("email"),
                username=raw_data.get("login"),
                name=raw_data.get("name"),
                avatar_url=raw_data.get("avatar_url"),
                raw_data=raw_data,
            )
        elif provider_name == "google":
            return OAuthUserInfo(
                id=str(raw_data.get("id", "")),
                email=raw_data.get("email"),
                username=raw_data.get("email", "").split("@")[0],
                name=raw_data.get("name"),
                avatar_url=raw_data.get("picture"),
                raw_data=raw_data,
            )
        else:
            # Generic fallback
            return OAuthUserInfo(
                id=str(raw_data.get("id", "")),
                email=raw_data.get("email"),
                username=raw_data.get("username") or raw_data.get("login"),
                name=raw_data.get("name"),
                raw_data=raw_data,
            )

    async def _find_or_create_user(
        self, provider: OAuthProvider, user_info: OAuthUserInfo
    ) -> tuple[User, bool]:
        """Find existing user or create new one"""
        is_new_user = False

        # First, check if social login already exists
        social_login = await self._social_login_repository.get_by_provider_user_id(
            self._db, provider.name, user_info.id
        )

        if social_login and social_login.user:
            # Existing social login
            user = social_login.user
            if not user.is_active():
                raise ActionNotAllowed("Account is inactive")
            return user, is_new_user

        # Check if user exists by email
        user = None
        if user_info.email:
            user = await self._user_repository.get_by_email(self._db, user_info.email)

        if user:
            # Link existing user to social login
            await self._social_login_repository.create(
                self._db,
                SocialLoginCreate(
                    user_id=user.id,
                    provider=provider.name,
                    provider_user_id=user_info.id,
                ),
            )
            # Update user's provider status if it's still local
            if user.provider_status == "local":
                user.provider_status = provider.name
        else:
            # Create new user
            if not auth_config.USER_REGISTRATION_ALLOWED:
                raise ActionNotAllowed("User registration is not allowed")

            if not user_info.email:
                raise InvalidInput("Email is required for user registration")

            # Create user
            user_data = UserCreate(
                username=user_info.username or user_info.name or f"user_{user_info.id}",
                email=user_info.email,
                password=None,  # No password for OAuth users
                provider_status=provider.name,
            )

            user = await self._user_repository.create(self._db, user_data)

            # Create social login link
            await self._social_login_repository.create(
                self._db,
                SocialLoginCreate(
                    user_id=user.id,
                    provider=provider.name,
                    provider_user_id=user_info.id,
                ),
            )

            is_new_user = True

            # Dispatch user created event
            self._events.dispatch(UserCreated(**user.to_dict()))

        await self._user_repository.commit(self._db)
        return user, is_new_user

    async def _generate_tokens(self, user: User) -> TokenGroup:
        """Generate JWT and refresh tokens"""
        access_token = security.generate_access_token(
            data={"sub": user.id},
            expires_delta=timedelta(minutes=auth_config.ACCESS_TOKEN_EXPIRE_MINUTES),
        )

        refresh_token_data = RefreshTokenBase(
            token=security.generate_refresh_token(),
            user_id=user.id,
            expires_at=datetime.now(UTC)
            + timedelta(days=auth_config.REFRESH_TOKEN_EXPIRE_DAYS),
        )

        await self._refresh_token_repository.upsert(
            db=self._db, data=refresh_token_data
        )
        await self._refresh_token_repository.commit(self._db)

        return TokenGroup(access_token=access_token, refresh_token=refresh_token_data)

    async def link_social_account(
        self, user: User, provider_name: str, code: str, state: str
    ) -> SocialLogin:
        """Link social account to existing user"""
        # Verify state
        cached_state = await self._cache.get(f"oauth_state:{state}")
        if not cached_state or cached_state["provider"] != provider_name.lower():
            raise InvalidInput("Invalid or expired OAuth state")

        await self._cache.delete(f"oauth_state:{state}")

        provider = await self.get_provider(provider_name.lower())
        if not provider:
            raise InvalidInput(f"OAuth provider '{provider_name}' not found")

        # Check if user already linked to this provider
        existing_link = await self._social_login_repository.get_by_user_and_provider(
            self._db, user.id, provider.name
        )
        if existing_link:
            raise InvalidInput(f"Account already linked to {provider.name}")

        # Exchange code for token and get user info
        access_token = await self._exchange_code_for_token(provider, code)
        user_info = await self._get_user_info(provider, access_token)

        # Check if this social account is already linked to another user
        existing_social = await self._social_login_repository.get_by_provider_user_id(
            self._db, provider.name, user_info.id
        )
        if existing_social:
            raise InvalidInput(f"This {provider.name} account is already linked to another user")

        # Create social login link
        social_login = await self._social_login_repository.create(
            self._db,
            SocialLoginCreate(
                user_id=user.id,
                provider=provider.name,
                provider_user_id=user_info.id,
            ),
        )

        await self._social_login_repository.commit(self._db)
        return social_login

    async def unlink_social_account(self, user: User, provider_name: str) -> None:
        """Unlink social account from user"""
        provider = await self.get_provider(provider_name.lower())
        if not provider:
            raise InvalidInput(f"OAuth provider '{provider_name}' not found")

        social_login = await self._social_login_repository.get_by_user_and_provider(
            self._db, user.id, provider.name
        )
        if not social_login:
            raise InvalidInput(f"No {provider.name} account linked")

        # Don't allow unlinking if it's the only auth method and no password
        if not user.password_hash:
            # Count linked accounts
            user_socials = await self._db.execute(
                select(SocialLogin).where(SocialLogin.user_id == user.id)
            )
            if len(user_socials.scalars().all()) <= 1:
                raise ActionNotAllowed("Cannot unlink the only authentication method")

        await self._social_login_repository.delete(
            self._db, model=social_login, is_soft=False
        )
        await self._social_login_repository.commit(self._db)
