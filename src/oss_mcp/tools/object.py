"""Object management tools"""

import base64

from fastmcp import FastMCP
from fastmcp.dependencies import Depends

from ..backends.base import StorageBackend
from ..dependencies import get_storage_backend


def register_object_tools(mcp: FastMCP) -> None:
    """Register object-related tools"""

    @mcp.tool
    async def list_objects(
        bucket_name: str,
        prefix: str = "",
        max_keys: int = 100,
        storage: StorageBackend = Depends(get_storage_backend),
    ) -> list[dict]:
        """List objects in a storage bucket

        Args:
            bucket_name: Bucket name
            prefix: Object key prefix for filtering
            max_keys: Maximum number of objects to return (default: 100)
        """
        objects = await storage.list_objects(bucket_name, prefix, max_keys)
        return [
            {
                "key": obj.key,
                "size": obj.size,
                "last_modified": obj.last_modified,
                "etag": obj.etag,
            }
            for obj in objects
        ]

    @mcp.tool
    async def get_object(
        bucket_name: str,
        object_key: str,
        storage: StorageBackend = Depends(get_storage_backend),
    ) -> dict:
        """Get object content

        Args:
            bucket_name: Bucket name
            object_key: Object key (path)

        Returns:
            Object content (text or base64-encoded binary)
        """
        data = await storage.get_object(bucket_name, object_key)
        try:
            content = data.decode("utf-8")
            return {"key": object_key, "content": content, "encoding": "utf-8"}
        except UnicodeDecodeError:
            content = base64.b64encode(data).decode("ascii")
            return {"key": object_key, "content": content, "encoding": "base64"}

    @mcp.tool
    async def put_object(
        bucket_name: str,
        object_key: str,
        content: str,
        content_type: str = "text/plain",
        encoding: str = "utf-8",
        storage: StorageBackend = Depends(get_storage_backend),
    ) -> dict:
        """Upload an object

        Args:
            bucket_name: Bucket name
            object_key: Object key (path)
            content: Object content (text or base64-encoded)
            content_type: Content type (default: text/plain)
            encoding: Content encoding, utf-8 or base64 (default: utf-8)
        """
        if encoding == "base64":
            data = base64.b64decode(content)
        else:
            data = content.encode("utf-8")

        result = await storage.put_object(bucket_name, object_key, data, content_type)
        return {
            "success": True,
            "key": result.key,
            "size": result.size,
            "etag": result.etag,
        }

    @mcp.tool
    async def delete_object(
        bucket_name: str,
        object_key: str,
        storage: StorageBackend = Depends(get_storage_backend),
    ) -> dict:
        """Delete an object

        Args:
            bucket_name: Bucket name
            object_key: Object key (path)
        """
        await storage.delete_object(bucket_name, object_key)
        return {"success": True, "bucket_name": bucket_name, "key": object_key}

    @mcp.tool
    async def get_object_info(
        bucket_name: str,
        object_key: str,
        storage: StorageBackend = Depends(get_storage_backend),
    ) -> dict:
        """Get object metadata

        Args:
            bucket_name: Bucket name
            object_key: Object key (path)
        """
        info = await storage.get_object_info(bucket_name, object_key)
        return {
            "key": info.key,
            "size": info.size,
            "last_modified": info.last_modified,
            "etag": info.etag,
            "content_type": info.content_type,
        }

    @mcp.tool
    async def generate_presigned_url(
        bucket_name: str,
        object_key: str,
        expires_in: int = 3600,
        method: str = "GET",
        storage: StorageBackend = Depends(get_storage_backend),
    ) -> dict:
        """Generate a presigned URL for object access

        Args:
            bucket_name: Bucket name
            object_key: Object key (path)
            expires_in: URL validity period in seconds (default: 3600)
            method: HTTP method, GET or PUT (default: GET)
        """
        result = await storage.generate_presigned_url(bucket_name, object_key, expires_in, method)
        return {
            "url": result.url,
            "expires_in": result.expires_in,
            "method": method,
        }
