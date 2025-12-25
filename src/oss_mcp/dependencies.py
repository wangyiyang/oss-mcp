"""Dependency injection for storage backend"""

from fastmcp.dependencies import Depends

from .backends.base import StorageBackend
from .backends.minio import MinioBackend
from .config import Settings, get_settings

# Global storage backend instance (initialized in lifespan)
_storage_backend: StorageBackend | None = None


def set_storage_backend(backend: StorageBackend) -> None:
    """Set the global storage backend instance"""
    global _storage_backend
    _storage_backend = backend


def get_storage_backend() -> StorageBackend:
    """Get the storage backend instance (for dependency injection)"""
    if _storage_backend is None:
        raise RuntimeError("Storage backend not initialized")
    return _storage_backend


def create_backend(settings: Settings | None = None) -> StorageBackend:
    """Create a storage backend based on configuration"""
    if settings is None:
        settings = get_settings()

    if settings.backend_type == "minio":
        return MinioBackend(
            endpoint=settings.endpoint,
            access_key=settings.access_key,
            secret_key=settings.secret_key,
            secure=settings.secure,
            region=settings.region,
        )

    raise ValueError(f"Unsupported backend type: {settings.backend_type}")


# Dependency injection shortcut
Storage = Depends(get_storage_backend)
