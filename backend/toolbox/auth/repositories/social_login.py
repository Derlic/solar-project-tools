from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from toolbox.auth.models.social_login import SocialLogin
from toolbox.auth.schemas.social_login import SocialLoginCreate, SocialLoginUpdate
from toolbox.core.db import BaseRepository


class SocialLoginRepository(
    BaseRepository[SocialLogin, SocialLoginCreate, SocialLoginUpdate]
):
    async def get_by_provider_user_id(
        self, db: AsyncSession, provider: str, provider_user_id: str
    ) -> SocialLogin | None:
        result = await db.execute(
            select(SocialLogin)
            .options(selectinload(SocialLogin.user))
            .where(
                SocialLogin.provider == provider,
                SocialLogin.provider_user_id == provider_user_id,
            )
        )
        return result.unique().scalar_one_or_none()

    async def get_by_user_and_provider(
        self, db: AsyncSession, user_id: int, provider: str
    ) -> SocialLogin | None:
        result = await db.execute(
            select(SocialLogin).where(
                SocialLogin.user_id == user_id, SocialLogin.provider == provider
            )
        )
        return result.scalars().first()

    async def create(self, db: AsyncSession, data: SocialLoginCreate) -> SocialLogin:
        return await super().create(db=db, data=data)

    async def update(
        self, db: AsyncSession, model: SocialLogin, data: SocialLoginUpdate
    ) -> SocialLogin:
        return await super().update(db=db, model=model, data=data)


social_login_repository = SocialLoginRepository(SocialLogin)
