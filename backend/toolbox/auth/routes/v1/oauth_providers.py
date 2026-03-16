from fastapi import APIRouter, Depends, HTTPException
from fastapi import status as http_status

from toolbox.auth.deps import ActiveUserGetter, OAuthProviderService
from toolbox.auth.schemas.oauth_provider import (
    OAuthProviderCreate,
    OAuthProviderResponse,
    OAuthProviderUpdate,
)
from toolbox.core.api import ConfigurableRateLimiter, Response

router = APIRouter(
    dependencies=[
        Depends(ConfigurableRateLimiter(times=10, seconds=60)),
        Depends(ActiveUserGetter()),  # Require authentication
    ]
)


@router.post("")
async def create_provider(
    request: OAuthProviderCreate,
    provider_service: OAuthProviderService,
) -> Response[OAuthProviderResponse]:
    """Create new OAuth provider configuration"""
    provider = await provider_service.create(request)
    return Response(
        data=OAuthProviderResponse.model_validate(provider),
        message="OAuth provider created successfully",
    )


@router.get("/{provider_id}")
async def get_provider(
    provider_id: int,
    provider_service: OAuthProviderService,
) -> Response[OAuthProviderResponse]:
    """Get OAuth provider by ID"""
    provider = await provider_service.get(provider_id)
    if not provider:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="OAuth provider not found",
        )

    return Response(data=OAuthProviderResponse.model_validate(provider))


@router.put("/{provider_id}")
async def update_provider(
    provider_id: int,
    request: OAuthProviderUpdate,
    provider_service: OAuthProviderService,
) -> Response[OAuthProviderResponse]:
    """Update OAuth provider configuration"""
    provider = await provider_service.update(provider_id, request)
    if not provider:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="OAuth provider not found",
        )

    return Response(
        data=OAuthProviderResponse.model_validate(provider),
        message="OAuth provider updated successfully",
    )


@router.delete("/{provider_id}")
async def delete_provider(
    provider_id: int,
    provider_service: OAuthProviderService,
) -> Response:
    """Delete OAuth provider configuration"""
    success = await provider_service.delete(provider_id)
    if not success:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="OAuth provider not found",
        )

    return Response(message="OAuth provider deleted successfully")
