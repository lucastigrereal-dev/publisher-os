"""
JWT Manager - Shared Authentication
Token compartilhado entre FastAPI (Python) e servicos auxiliares.
"""

import os
from datetime import datetime, timedelta
from typing import Dict, List

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

SECRET = os.getenv("JWT_SECRET")
if not SECRET:
    raise ValueError("JWT_SECRET env var nao configurado!")

ALGORITHM = "HS256"


def create_internal_token(service: str, scopes: List[str] = None) -> str:
    if scopes is None:
        scopes = ["internal"]

    payload = {
        "sub": f"service:{service}",
        "scopes": scopes,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(hours=24),
        "type": "service",
    }
    return jwt.encode(payload, SECRET, algorithm=ALGORITHM)


def verify_token(token: str) -> Dict:
    try:
        return jwt.decode(token, SECRET, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError as exc:
        raise ValueError("Token expirado") from exc
    except jwt.InvalidTokenError as exc:
        raise ValueError(f"Token invalido: {str(exc)}") from exc


def create_user_token(user_id: str, email: str, scopes: List[str] = None) -> str:
    if scopes is None:
        scopes = ["user"]

    payload = {
        "sub": user_id,
        "email": email,
        "scopes": scopes,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(days=7),
        "type": "user",
    }
    return jwt.encode(payload, SECRET, algorithm=ALGORITHM)


def has_scope(token_payload: Dict, required_scope: str) -> bool:
    scopes = token_payload.get("scopes", [])
    return required_scope in scopes or "admin" in scopes


bearer_scheme = HTTPBearer()


async def require_internal_service(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> Dict:
    try:
        payload = verify_token(credentials.credentials)
        if payload.get("type") != "service":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Token deve ser de servico interno",
            )
        if not has_scope(payload, "internal"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Scope 'internal' necessario",
            )
        return payload
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)
        ) from exc


async def require_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> Dict:
    try:
        payload = verify_token(credentials.credentials)
        if payload.get("type") != "user":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Token deve ser de usuario",
            )
        return payload
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)
        ) from exc
