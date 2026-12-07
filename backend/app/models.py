from pydantic import BaseModel, Field, HttpUrl, field_validator
import re

class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=180)
    count: int = Field(default=10, ge=1, le=20)

    @field_validator("query")
    @classmethod
    def clean_query(cls, value: str):
        value = value.strip()
        if any(ord(c) < 32 for c in value):
            raise ValueError("Control characters are not allowed")
        return value

class UsernameRequest(BaseModel):
    username: str = Field(min_length=2, max_length=40)
    consent_confirmed: bool
    count: int = Field(default=10, ge=1, le=20)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str):
        value = value.strip()
        if not re.fullmatch(r"[A-Za-z0-9_.-]{2,40}", value):
            raise ValueError("Use 2-40 letters, numbers, dots, underscores or hyphens")
        return value

class DomainRequest(BaseModel):
    domain: str = Field(min_length=3, max_length=253)

    @field_validator("domain")
    @classmethod
    def normalize_domain(cls, value: str):
        value = value.strip().lower().rstrip(".")
        if "://" in value or "/" in value or "@" in value:
            raise ValueError("Enter a domain only, not a URL or email")
        if not re.fullmatch(r"(?=.{3,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", value):
            raise ValueError("Enter a valid public domain")
        return value

class ExposureRequest(DomainRequest):
    authorization_confirmed: bool
