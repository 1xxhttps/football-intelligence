import os, hmac, hashlib
from passlib.hash import bcrypt

def password_hash(password: str) -> str:
    return bcrypt.hash(password)

def password_ok(password: str, hashed: str) -> bool:
    try:
        return bcrypt.verify(password, hashed)
    except Exception:
        return False

def session_token(secret: str, username: str) -> str:
    return hmac.new(secret.encode(), username.encode(), hashlib.sha256).hexdigest()
