from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
)

from psycopg.errors import UniqueViolation

from app.core.config import get_settings

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    UserResponse,
    TokenResponse,
)

from app.repositories.user_repository import UserRepository

from app.security.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    require_roles,
    DUMMY_HASH,
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201,
)
def register(
    payload: RegisterRequest,
    request: Request,
):

    password_hash = hash_password(
        payload.password.get_secret_value()
    )

    try:

        with request.app.state.app_pool.connection() as conn:

            user = UserRepository.create_user(
                conn,
                payload.name,
                str(payload.email),
                password_hash,
            )

    except UniqueViolation:

        raise HTTPException(
            status_code=409,
            detail="Email already registered",
        )

    return user


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    payload: LoginRequest,
    request: Request,
):

    settings = get_settings()

    with request.app.state.app_pool.connection() as conn:

        user = UserRepository.get_by_email(
            conn,
            str(payload.email),
        )

    stored_hash = (
        user["password_hash"]
        if user
        else DUMMY_HASH
    )

    password_valid = verify_password(
        payload.password.get_secret_value(),
        stored_hash,
    )

    if (
        not user
        or not password_valid
        or not user["is_active"]
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    token = create_access_token(
        user["id"]
    )

    return TokenResponse(
        access_token=token,

        expires_in=(
            settings.jwt_access_token_expire_minutes
            * 60
        ),
    )


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_profile(
    user=Depends(get_current_user),
):

    return user


@router.get("/admin-check")
def admin_check(
    user=Depends(require_roles("admin")),
):

    return {
        "status": "authorized",
        "role": user["role"],
        "message": "Admin access granted",
    }
