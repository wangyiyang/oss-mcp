"""Bucket management tools"""

from fastmcp import FastMCP
from fastmcp.dependencies import Depends

from ..backends.base import StorageBackend
from ..dependencies import get_storage_backend


def register_bucket_tools(mcp: FastMCP) -> None:
    """Register bucket-related tools"""

    @mcp.tool
    async def list_buckets(
        storage: StorageBackend = Depends(get_storage_backend),
    ) -> list[dict]:
        """List all storage buckets

        Returns a list of all available buckets with their names and creation dates.
        """
        buckets = await storage.list_buckets()
        return [{"name": b.name, "creation_date": b.creation_date} for b in buckets]

    @mcp.tool
    async def create_bucket(
        bucket_name: str,
        storage: StorageBackend = Depends(get_storage_backend),
    ) -> dict:
        """Create a new storage bucket

        Args:
            bucket_name: Bucket name (lowercase letters, numbers, hyphens only)
        """
        await storage.create_bucket(bucket_name)
        return {"success": True, "bucket_name": bucket_name}

    @mcp.tool
    async def delete_bucket(
        bucket_name: str,
        storage: StorageBackend = Depends(get_storage_backend),
    ) -> dict:
        """Delete a storage bucket

        Args:
            bucket_name: Name of the bucket to delete (must be empty)
        """
        await storage.delete_bucket(bucket_name)
        return {"success": True, "bucket_name": bucket_name}

    @mcp.tool
    async def bucket_exists(
        bucket_name: str,
        storage: StorageBackend = Depends(get_storage_backend),
    ) -> dict:
        """Check if a storage bucket exists

        Args:
            bucket_name: Bucket name to check
        """
        exists = await storage.bucket_exists(bucket_name)
        return {"bucket_name": bucket_name, "exists": exists}
