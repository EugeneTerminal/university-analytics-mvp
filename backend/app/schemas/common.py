from typing import Any

from pydantic import BaseModel, ConfigDict


class MessageResponse(BaseModel):
    message: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict[str, Any]


class PaginationMeta(BaseModel):
    total: int


class ModelBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)
