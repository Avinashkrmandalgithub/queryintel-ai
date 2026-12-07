from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    SecretStr,
)


class RegisterRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    name: str = Field(min_length=2, max_length=100)

    email: EmailStr

    password: SecretStr = Field(
        min_length=12,
        max_length=128,
    )


class LoginRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    email: EmailStr

    password: SecretStr = Field(
        min_length=1,
        max_length=128,
    )


class UserResponse(BaseModel):

    id: UUID
    name: str
    email: EmailStr

    role: Literal["admin", "manager", "analyst"]

    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):

    access_token: str

    token_type: str = "bearer"

    expires_in: int


class UpdateProfileRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    name: str = Field(
        min_length=2,
        max_length=100,
    )
