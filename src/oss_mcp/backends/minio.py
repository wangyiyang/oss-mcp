"""MinIO storage backend implementation"""

import io
from datetime import timedelta

from miniopy_async import Minio

from .base import BucketInfo, ObjectInfo, PresignedUrlResult, StorageBackend


class MinioBackend(StorageBackend):
    """MinIO storage backend implementation"""

    def __init__(
        self,
        endpoint: str,
        access_key: str,
        secret_key: str,
        secure: bool = True,
        region: str | None = None,
    ):
        self._client = Minio(
            endpoint=endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure,
            region=region,
        )

    async def list_buckets(self) -> list[BucketInfo]:
        """List all buckets"""
        buckets = await self._client.list_buckets()
        return [
            BucketInfo(
                name=b.name,
                creation_date=b.creation_date.isoformat() if b.creation_date else None,
            )
            for b in buckets
        ]

    async def create_bucket(self, bucket_name: str) -> bool:
        """Create a bucket"""
        await self._client.make_bucket(bucket_name)
        return True

    async def delete_bucket(self, bucket_name: str) -> bool:
        """Delete a bucket"""
        await self._client.remove_bucket(bucket_name)
        return True

    async def bucket_exists(self, bucket_name: str) -> bool:
        """Check if a bucket exists"""
        return await self._client.bucket_exists(bucket_name)

    async def list_objects(
        self,
        bucket_name: str,
        prefix: str = "",
        max_keys: int = 1000,
    ) -> list[ObjectInfo]:
        """List objects in a bucket"""
        objects = []
        async for obj in self._client.list_objects(
            bucket_name,
            prefix=prefix,
            recursive=True,
        ):
            if len(objects) >= max_keys:
                break
            objects.append(
                ObjectInfo(
                    key=obj.object_name,
                    size=obj.size or 0,
                    last_modified=obj.last_modified.isoformat() if obj.last_modified else None,
                    etag=obj.etag,
                )
            )
        return objects

    async def get_object(self, bucket_name: str, object_key: str) -> bytes:
        """Get object content"""
        response = await self._client.get_object(bucket_name, object_key)
        try:
            return await response.read()
        finally:
            await response.close()
            response.release()

    async def put_object(
        self,
        bucket_name: str,
        object_key: str,
        data: bytes,
        content_type: str | None = None,
    ) -> ObjectInfo:
        """Upload an object"""
        result = await self._client.put_object(
            bucket_name,
            object_key,
            io.BytesIO(data),
            length=len(data),
            content_type=content_type or "application/octet-stream",
        )
        return ObjectInfo(
            key=object_key,
            size=len(data),
            etag=result.etag,
        )

    async def delete_object(self, bucket_name: str, object_key: str) -> bool:
        """Delete an object"""
        await self._client.remove_object(bucket_name, object_key)
        return True

    async def get_object_info(self, bucket_name: str, object_key: str) -> ObjectInfo:
        """Get object metadata"""
        stat = await self._client.stat_object(bucket_name, object_key)
        return ObjectInfo(
            key=stat.object_name,
            size=stat.size or 0,
            last_modified=stat.last_modified.isoformat() if stat.last_modified else None,
            etag=stat.etag,
            content_type=stat.content_type,
        )

    async def generate_presigned_url(
        self,
        bucket_name: str,
        object_key: str,
        expires_in: int = 3600,
        method: str = "GET",
    ) -> PresignedUrlResult:
        """Generate a presigned URL"""
        expires = timedelta(seconds=expires_in)

        if method.upper() == "GET":
            url = await self._client.presigned_get_object(
                bucket_name,
                object_key,
                expires=expires,
            )
        else:
            url = await self._client.presigned_put_object(
                bucket_name,
                object_key,
                expires=expires,
            )

        return PresignedUrlResult(url=url, expires_in=expires_in)

    async def close(self) -> None:
        """Close the connection"""
        # miniopy-async client doesn't require explicit close
        pass
