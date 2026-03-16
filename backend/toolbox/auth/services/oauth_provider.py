from sqlalchemy.ext.asyncio import AsyncSession

from toolbox.auth.exceptions import InvalidInput
from toolbox.auth.models.oauth_provider import OAuthProvider
from toolbox.auth.repositories.oauth_provider import oauth_provider_repository
from toolbox.auth.schemas.oauth_provider import OAuthProviderCreate, OAuthProviderUpdate
from toolbox.core.db import DatabaseException


class OAuthProviderService:
    def __init__(self, db: AsyncSession):
        self._db = db
        self._repository = oauth_provider_repository

    async def create(self, data: OAuthProviderCreate) -> OAuthProvider:
        # Check if provider already exists
        existing = await self._repository.get_by_name(self._db, data.name.lower())
        if existing:
            raise InvalidInput(f"OAuth provider '{data.name}' already exists")

        try:
            provider = await self._repository.create(self._db, data)
            await self._repository.commit(self._db)
            return provider
        except DatabaseException:
            raise InvalidInput("Failed to create OAuth provider")

    async def get(self, provider_id: int) -> OAuthProvider | None:
        return await self._repository.get(self._db, provider_id)

    async def update(
        self, provider_id: int, data: OAuthProviderUpdate
    ) -> OAuthProvider | None:
        provider = await self._repository.get(self._db, provider_id)
        if not provider:
            return None

        try:
            updated_provider = await self._repository.update(self._db, provider, data)
            await self._repository.commit(self._db)
            return updated_provider
        except DatabaseException:
            raise InvalidInput("Failed to update OAuth provider")

    async def delete(self, provider_id: int) -> bool:
        provider = await self._repository.get(self._db, provider_id)
        if not provider:
            return False

        await self._repository.delete(self._db, model=provider, is_soft=True)
        await self._repository.commit(self._db)
        return True
