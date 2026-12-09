"""Authentication helpers: password hashing (bcrypt) and HS256 JWT tokens."""

import base64
import hashlib
import hmac
import json
import os
import time
from typing import Any, Dict

try:
    import bcrypt as _bcrypt  # type: ignore
except ImportError:
    _bcrypt = None

try:
    import jwt as _pyjwt  # type: ignore
except ImportError:
    _pyjwt = None

DEMO_USER = {
    "email": "demo@judge.dev",
    "nickname": "aws_student",
    "password": "demo1234!",
}

DEMO_USERS = [
    {
        "key": "student",
        "email": DEMO_USER["email"],
        "nickname": DEMO_USER["nickname"],
        "password": DEMO_USER["password"],
    },
    {
        "key": "tester2",
        "email": "tester2@judge.dev",
        "nickname": "cloud_tester2",
        "password": DEMO_USER["password"],
    },
    {
        "key": "tester3",
        "email": "tester3@judge.dev",
        "nickname": "cloud_tester3",
        "password": DEMO_USER["password"],
    },
]
DEMO_USERS_BY_KEY = {u["key"]: u for u in DEMO_USERS}


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt (or stdlib PBKDF2 in offline test envs)."""
    if _bcrypt is not None:
        return _bcrypt.hashpw(password.encode("utf-8"), _bcrypt.gensalt(rounds=10)).decode("utf-8")
    # shortcut: stdlib PBKDF2 fallback when bcrypt is unavailable in offline local test env; production EC2 installs bcrypt==4.2.1.
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"pbkdf2${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored bcrypt or PBKDF2 hash."""
    if stored_hash.startswith("pbkdf2$"):
        _, salt_hex, dk_hex = stored_hash.split("$", 2)
        dk = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 100_000
        )
        return hmac.compare_digest(dk.hex(), dk_hex)
    if _bcrypt is not None:
        return _bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8"))
    return False


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(segment: str) -> bytes:
    pad = "=" * ((4 - len(segment) % 4) % 4)
    return base64.urlsafe_b64decode(segment + pad)


def create_access_token(payload: Dict[str, Any], secret: str, expires_sec: int = 3600) -> str:
    """Issue an HS256 JWT token with expiration."""
    claims = dict(payload)
    claims["exp"] = int(time.time()) + expires_sec
    if _pyjwt is not None:
        return _pyjwt.encode(claims, secret, algorithm="HS256")
    # shortcut: stdlib HS256 JWT fallback when PyJWT is unavailable in offline local test env; production EC2 installs PyJWT==2.10.1.
    header = _b64url_encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode("utf-8"))
    body = _b64url_encode(json.dumps(claims).encode("utf-8"))
    sig = hmac.new(secret.encode("utf-8"), f"{header}.{body}".encode("ascii"), hashlib.sha256).digest()
    return f"{header}.{body}.{_b64url_encode(sig)}"


def decode_access_token(token: str, secret: str) -> Dict[str, Any]:
    """Validate and decode an HS256 JWT token; raises ValueError on invalid/expired."""
    if _pyjwt is not None:
        try:
            return _pyjwt.decode(token, secret, algorithms=["HS256"])
        except Exception as exc:
            raise ValueError(str(exc)) from exc
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Invalid token format")
    header_b64, body_b64, sig_b64 = parts
    expected_sig = hmac.new(
        secret.encode("utf-8"),
        f"{header_b64}.{body_b64}".encode("ascii"),
        hashlib.sha256,
    ).digest()
    if not hmac.compare_digest(_b64url_encode(expected_sig), sig_b64):
        raise ValueError("Invalid token signature")
    claims = json.loads(_b64url_decode(body_b64).decode("utf-8"))
    if int(claims.get("exp", 0)) < int(time.time()):
        raise ValueError("Token expired")
    return claims
