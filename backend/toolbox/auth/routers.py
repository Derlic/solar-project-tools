from fastapi import APIRouter

from toolbox.auth.routes.v1 import auth, oauth, oauth_providers, profile, users

router_v1 = APIRouter()
router_v1.include_router(auth.router, prefix="/auth", tags=["auth"])
router_v1.include_router(oauth.router, prefix="/oauth", tags=["oauth"])
router_v1.include_router(
    oauth_providers.router, prefix="/oauth-providers", tags=["oauth-providers"]
)
router_v1.include_router(users.router, prefix="/users", tags=["users"])
router_v1.include_router(profile.router, prefix="/profile", tags=["profile"])
