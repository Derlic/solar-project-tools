from fastapi import APIRouter, Depends, HTTPException
from pydantic import HttpUrl

from toolbox.auth.deps import ActiveUserModel, OAuthService
from toolbox.auth.exceptions import ActionNotAllowed, InvalidInput
from toolbox.auth.schemas.oauth import (
    OAuthCallbackRequest,
    OAuthInitiateRequest,
    OAuthInitiateResponse,
    OAuthLoginResponse,
)
from toolbox.auth.schemas.social_login import SocialLoginResponse
from toolbox.auth.schemas.user import UserResponse
from toolbox.core.api import ConfigurableRateLimiter, Response

router = APIRouter(dependencies=[Depends(ConfigurableRateLimiter(times=5, seconds=60))])


@router.post("/{provider}/initiate")
async def initiate_oauth(
    provider: str,
    request: OAuthInitiateRequest,
    oauth_service: OAuthService,
) -> Response[OAuthInitiateResponse]:
    """Initiate OAuth flow for the specified provider"""
    try:
        authorization_url, state = await oauth_service.initiate_oauth(
            provider_name=provider, redirect_url=request.redirect_url
        )
    except (InvalidInput, ActionNotAllowed) as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

    return Response(
        data=OAuthInitiateResponse(authorization_url=HttpUrl(authorization_url), state=state)
    )


@router.post("/{provider}/callback")
async def oauth_callback(
    provider: str,
    request: OAuthCallbackRequest,
    oauth_service: OAuthService,
) -> Response[OAuthLoginResponse]:
    """Handle OAuth callback and complete authentication"""
    try:
        tokens, user, is_new_user = await oauth_service.handle_callback(
            provider_name=provider, code=request.code, state=request.state
        )
    except (InvalidInput, ActionNotAllowed) as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

    return Response(
        data=OAuthLoginResponse(
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token.token,
            user=UserResponse.model_validate(user).model_dump(),
            is_new_user=is_new_user,
        )
    )


@router.post("/{provider}/link")
async def link_social_account(
    provider: str,
    request: OAuthCallbackRequest,
    user: ActiveUserModel,
    oauth_service: OAuthService,
) -> Response[SocialLoginResponse]:
    """Link social account to authenticated user"""
    try:
        social_login = await oauth_service.link_social_account(
            user=user, provider_name=provider, code=request.code, state=request.state
        )
    except (InvalidInput, ActionNotAllowed) as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

    return Response(
        data=SocialLoginResponse.model_validate(social_login),
        message=f"Successfully linked {provider} account",
    )


@router.delete("/{provider}/unlink")
async def unlink_social_account(
    provider: str,
    user: ActiveUserModel,
    oauth_service: OAuthService,
) -> Response:
    """Unlink social account from authenticated user"""
    try:
        await oauth_service.unlink_social_account(user=user, provider_name=provider)
    except (InvalidInput, ActionNotAllowed) as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

    return Response(message=f"Successfully unlinked {provider} account")
