from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBearer
from fastapi.security import HTTPAuthorizationCredentials

from pwdlib import PasswordHash

from app.core.config import get_settings
from app.repositories.user_repository import UserRepository


ALGORITHM = "HS256"

ISSUER = "queryintel-ai"
AUDIENCE = "queryintel-api"

password_hasher = PasswordHash.recommended()

DUMMY_HASH = password_hasher.hash(
    "queryintel-dummy-password"
)

bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:

    return password_hasher.hash(password)


def verify_password(
    password: str,
    hashed_password: str,
) -> bool:

    return password_hasher.verify(
        password,
        hashed_password,
    )


def create_access_token(user_id: UUID) -> str:

    settings = get_settings()

    now = datetime.now(timezone.utc)

    expires_at = now + timedelta(
        minutes=settings.jwt_access_token_expire_minutes
    )

    payload = {
        "sub": str(user_id),
        "iss": ISSUER,
        "aud": AUDIENCE,
        "iat": now,
        "exp": expires_at,
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=ALGORITHM,
    )


def unauthorized():

    return HTTPException(
        status_code=401,
        detail="Invalid or expired authentication credentials",
        headers={
            "WWW-Authenticate": "Bearer"
        },
    )


def decode_access_token(token: str) -> UUID:

    settings = get_settings()

    try:

        payload = jwt.decode(
            token,
            settings.jwt_secret_key.get_secret_value(),
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={
                "require": [
                    "sub",
                    "iss",
                    "aud",
                    "iat",
                    "exp",
                ]
            },
        )

        return UUID(payload["sub"])

    except (
        jwt.InvalidTokenError,
        ValueError,
        TypeError,
    ):

        raise unauthorized()


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme
    ),
):

    if credentials is not None:
        token = credentials.credentials

    else:
        # Browser cookie authentication
        if request.headers.get("X-QueryIntel-Client") != "browser":
            raise unauthorized()

        token = request.cookies.get("queryintel_access")

    if not token:
        raise unauthorized()

    user_id = decode_access_token(token)

    with request.app.state.app_pool.connection() as conn:

        user = UserRepository.get_by_id(
            conn,
            user_id,
        )

    if not user or not user["is_active"]:
        raise unauthorized()

    return user


def require_roles(*allowed_roles):

    def check_role(
        user=Depends(get_current_user),
    ):

        if user["role"] not in allowed_roles:

            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions",
            )

        return user

    return check_role
