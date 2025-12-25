"""OSS-MCP Server entry point"""

import logging
from contextlib import asynccontextmanager

from fastmcp import FastMCP
from fastmcp.server.middleware.logging import (
    LoggingMiddleware,
    StructuredLoggingMiddleware,
)
from fastmcp.utilities.logging import configure_logging

from .auth import create_jwt_verifier
from .config import get_settings
from .dependencies import create_backend, set_storage_backend
from .tools.bucket import register_bucket_tools
from .tools.object import register_object_tools

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(server: FastMCP):
    """Server lifespan management"""
    settings = get_settings()
    backend = create_backend(settings)
    set_storage_backend(backend)

    logger.info(
        "Storage backend initialized",
        extra={"backend_type": settings.backend_type, "endpoint": settings.endpoint},
    )

    try:
        yield {}
    finally:
        await backend.close()
        logger.info("Storage backend closed")


# Get settings
settings = get_settings()

# Configure logging
configure_logging(level=settings.log_level)

# Create JWT verifier for authentication
auth = create_jwt_verifier()

# Create MCP server
mcp = FastMCP(
    name="OSS MCP Server",
    instructions="""
    Object Storage MCP Server providing the following capabilities:
    - Bucket management: list, create, delete buckets
    - Object operations: upload, download, delete, list objects
    - Presigned URL generation for direct access

    Ensure storage backend connection is properly configured before use.
    """,
    lifespan=lifespan,
    auth=auth,
)

# Add logging middleware based on configuration
if settings.log_format == "json":
    mcp.add_middleware(StructuredLoggingMiddleware(include_payloads=settings.log_include_payloads))
else:
    mcp.add_middleware(LoggingMiddleware(include_payloads=settings.log_include_payloads))

# Register tools
register_bucket_tools(mcp)
register_object_tools(mcp)

if __name__ == "__main__":
    mcp.run(transport="http", host=settings.host, port=settings.port)
