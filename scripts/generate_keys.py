#!/usr/bin/env python3
"""RSA key pair generation script for JWT authentication"""

import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa


def generate_key_pair(key_size: int = 2048) -> tuple[bytes, bytes]:
    """Generate RSA key pair

    Returns:
        Tuple of (private_key_pem, public_key_pem)
    """
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=key_size,
    )

    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    return private_pem, public_pem


def create_sample_token(private_key_pem: bytes, audience: str = "oss-mcp") -> str:
    """Create a sample JWT token for testing

    Args:
        private_key_pem: Private key in PEM format
        audience: JWT audience

    Returns:
        JWT token string
    """
    try:
        import jwt
    except ImportError:
        return "# Install PyJWT to generate sample tokens: pip install PyJWT"

    now = datetime.now(timezone.utc)
    payload = {
        "sub": "test-user",
        "aud": audience,
        "iat": now,
        "exp": now + timedelta(hours=24),
    }

    token = jwt.encode(payload, private_key_pem, algorithm="RS256")
    return token


def main():
    parser = argparse.ArgumentParser(description="Generate RSA key pair for JWT authentication")
    parser.add_argument(
        "--output-dir",
        "-o",
        type=Path,
        default=Path("./keys"),
        help="Output directory for keys (default: ./keys)",
    )
    parser.add_argument(
        "--key-size",
        "-s",
        type=int,
        default=2048,
        choices=[2048, 4096],
        help="RSA key size (default: 2048)",
    )
    parser.add_argument(
        "--audience",
        "-a",
        type=str,
        default="oss-mcp",
        help="JWT audience (default: oss-mcp)",
    )

    args = parser.parse_args()

    # Create output directory
    args.output_dir.mkdir(parents=True, exist_ok=True)

    # Generate key pair
    print(f"Generating {args.key_size}-bit RSA key pair...")
    private_pem, public_pem = generate_key_pair(args.key_size)

    # Save keys
    private_key_path = args.output_dir / "private.pem"
    public_key_path = args.output_dir / "public.pem"

    private_key_path.write_bytes(private_pem)
    public_key_path.write_bytes(public_pem)

    print(f"Private key saved to: {private_key_path}")
    print(f"Public key saved to: {public_key_path}")

    # Generate sample token
    print("\n" + "=" * 60)
    print("Sample JWT Token (valid for 24 hours):")
    print("=" * 60)
    token = create_sample_token(private_pem, args.audience)
    print(token)

    print("\n" + "=" * 60)
    print("Configuration:")
    print("=" * 60)
    print(f"Set OSS_JWT_PUBLIC_KEY_PATH={public_key_path.absolute()}")
    print(f"Set OSS_JWT_AUDIENCE={args.audience}")

    print("\n" + "=" * 60)
    print("Token Signing Example (Python):")
    print("=" * 60)
    print(
        """
import jwt
from datetime import datetime, timedelta, timezone

private_key = open("keys/private.pem").read()

payload = {
    "sub": "user-id",
    "aud": "%s",
    "iat": datetime.now(timezone.utc),
    "exp": datetime.now(timezone.utc) + timedelta(hours=1),
}

token = jwt.encode(payload, private_key, algorithm="RS256")
print(f"Authorization: Bearer {token}")
"""
        % args.audience
    )

    return 0


if __name__ == "__main__":
    sys.exit(main())
