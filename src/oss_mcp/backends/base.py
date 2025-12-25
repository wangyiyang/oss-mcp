"""Storage backend abstract base class"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class BucketInfo:
    """Bucket information"""

    name: str
    creation_date: str | None = None


@dataclass
class ObjectInfo:
    """Object information"""

    key: str
    size: int
    last_modified: str | None = None
    etag: str | None = None
    content_type: str | None = None


@dataclass
class PresignedUrlResult:
    """Presigned URL result"""

    url: str
    expires_in: int


class StorageBackend(ABC):
    """Abstract base class for object storage backends"""

    @abstractmethod
    async def list_buckets(self) -> list[BucketInfo]:
        """List all buckets"""
        pass

    @abstractmethod
    async def create_bucket(self, bucket_name: str) -> bool:
        """Create a bucket"""
        pass

    @abstractmethod
    async def delete_bucket(self, bucket_name: str) -> bool:
        """Delete a bucket"""
        pass

    @abstractmethod
    async def bucket_exists(self, bucket_name: str) -> bool:
        """Check if a bucket exists"""
        pass

    @abstractmethod
    async def list_objects(
        self,
        bucket_name: str,
        prefix: str = "",
        max_keys: int = 1000,
    ) -> list[ObjectInfo]:
        """List objects in a bucket"""
        pass

    @abstractmethod
    async def get_object(self, bucket_name: str, object_key: str) -> bytes:
        """Get object content"""
        pass

    @abstractmethod
    async def put_object(
        self,
        bucket_name: str,
        object_key: str,
        data: bytes,
        content_type: str | None = None,
    ) -> ObjectInfo:
        """Upload an object"""
        pass

    @abstractmethod
    async def delete_object(self, bucket_name: str, object_key: str) -> bool:
        """Delete an object"""
        pass

    @abstractmethod
    async def get_object_info(self, bucket_name: str, object_key: str) -> ObjectInfo:
        """Get object metadata"""
        pass

    @abstractmethod
    async def generate_presigned_url(
        self,
        bucket_name: str,
        object_key: str,
        expires_in: int = 3600,
        method: str = "GET",
    ) -> PresignedUrlResult:
        """Generate a presigned URL"""
        pass

    @abstractmethod
    async def close(self) -> None:
        """Close the connection"""
        pass
