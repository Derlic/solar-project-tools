from sqlalchemy.ext.asyncio import AsyncSession

from toolbox.core.db import BaseRepository
from toolbox.auth.models.oauth_provider import OAuthProvider
from toolbox.auth.schemas.oauth_provider import OAuthProviderCreate, OAuthProviderUpdate


class OAuthProviderRepository(
    BaseRepository[OAuthProvider, OAuthProviderCreate, OAuthProviderUpdate]
):
    async def get_by_name(self, db: AsyncSession, name: str) -> OAuthProvider | None:
        result = await db.execute(
            OAuthProvider.select_not_deleted().where(OAuthProvider.name == name)
        )
        return result.scalars().first()

    async def create(
        self, db: AsyncSession, data: OAuthProviderCreate
    ) -> OAuthProvider:
        return await super().create(db=db, data=data)

    async def update(
        self, db: AsyncSession, model: OAuthProvider, data: OAuthProviderUpdate
    ) -> OAuthProvider:
        return await super().update(db=db, model=model, data=data)


oauth_provider_repository = OAuthProviderRepository(OAuthProvider)
