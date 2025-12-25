"""JWT authentication configuration"""

from fastmcp.server.auth import JWTVerifier

from .config import get_settings


def create_jwt_verifier() -> JWTVerifier:
    """Create JWT verifier from configuration"""
    settings = get_settings()
    public_key = settings.get_public_key()

    return JWTVerifier(
        public_key=public_key,
        audience=settings.jwt_audience,
    )
