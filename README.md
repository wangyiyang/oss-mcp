# OSS-MCP

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

Object Storage MCP Server built with [FastMCP](https://github.com/jlowin/fastmcp). Provides MCP tools for interacting with S3-compatible object storage (MinIO, AWS S3, etc.).

## Features

- MinIO/S3-compatible storage backend
- JWT authentication for secure access
- Streamable HTTP transport for production deployment
- Presigned URL support for direct client uploads/downloads
- Structured JSON logging

## Quick Start

### Using Docker Compose

```bash
# Generate JWT keys
python scripts/generate_keys.py

# Start services (MinIO + OSS-MCP)
docker compose up -d

# MCP server available at http://localhost:8000/mcp
# MinIO console at http://localhost:9001
```

### Local Development

```bash
# Install dependencies
uv sync

# Copy and configure environment
cp .env.example .env

# Generate JWT keys
python scripts/generate_keys.py

# Start MinIO (if not using Docker)
docker run -d -p 9000:9000 -p 9001:9001 \
  -e MINIO_ROOT_USER=minioadmin \
  -e MINIO_ROOT_PASSWORD=minioadmin \
  minio/minio server /data --console-address ":9001"

# Run server
uv run python -m oss_mcp.server
```

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `OSS_BACKEND_TYPE` | Storage backend type | `minio` |
| `OSS_ENDPOINT` | Storage endpoint | `localhost:9000` |
| `OSS_ACCESS_KEY` | Access key | `minioadmin` |
| `OSS_SECRET_KEY` | Secret key | `minioadmin` |
| `OSS_SECURE` | Use HTTPS | `false` |
| `OSS_JWT_PUBLIC_KEY_PATH` | Path to RSA public key | `./keys/public.pem` |
| `OSS_JWT_AUDIENCE` | JWT audience | `oss-mcp` |
| `OSS_HOST` | Server host | `0.0.0.0` |
| `OSS_PORT` | Server port | `8000` |
| `OSS_LOG_LEVEL` | Log level | `INFO` |
| `OSS_LOG_FORMAT` | Log format (json/text) | `json` |

## MCP Tools

| Tool | Description |
|------|-------------|
| `list_buckets` | List all buckets |
| `create_bucket` | Create a bucket |
| `delete_bucket` | Delete a bucket |
| `bucket_exists` | Check bucket existence |
| `list_objects` | List objects in bucket |
| `get_object` | Get object content |
| `put_object` | Upload object (supports base64) |
| `delete_object` | Delete object |
| `get_object_info` | Get object metadata |
| `generate_presigned_url` | Generate presigned URL for upload/download |

## Client Usage

```python
from fastmcp import Client

async with Client("http://localhost:8000/mcp") as client:
    # List buckets
    result = await client.call_tool("list_buckets", {})

    # Upload file
    result = await client.call_tool("put_object", {
        "bucket_name": "my-bucket",
        "object_key": "hello.txt",
        "content": "Hello, World!"
    })

    # Generate presigned URL for large file upload
    result = await client.call_tool("generate_presigned_url", {
        "bucket_name": "my-bucket",
        "object_key": "large-file.zip",
        "method": "PUT",
        "expires_in": 3600
    })
```

## License

MIT License - see [LICENSE](LICENSE) for details.
