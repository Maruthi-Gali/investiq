from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class DataSourceCreate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=150,
    )

    provider_type: str = Field(
        min_length=2,
        max_length=50,
    )

    base_url: str | None = Field(
        default=None,
        max_length=500,
    )

    market: str = Field(
        min_length=2,
        max_length=20,
    )

    is_active: bool = True

    @field_validator("name", "provider_type", "market")
    @classmethod
    def validate_required_strings(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty.")

        return value

    @field_validator("provider_type")
    @classmethod
    def validate_provider_type(cls, value: str) -> str:
        allowed_types = {
            "MARKET_DATA",
            "REGULATORY",
            "NEWS",
            "FX",
        }

        value = value.upper()

        if value not in allowed_types:
            raise ValueError(
                f"Invalid provider_type. Allowed values: {allowed_types}"
            )

        return value

    @field_validator("market")
    @classmethod
    def validate_market(cls, value: str) -> str:
        allowed_markets = {
            "INDIA",
            "US",
            "GLOBAL",
        }

        value = value.upper()

        if value not in allowed_markets:
            raise ValueError(
                f"Invalid market. Allowed values: {allowed_markets}"
            )

        return value

    @field_validator("base_url")
    @classmethod
    def validate_base_url(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()

            if not value:
                return None

            if not value.startswith(("http://", "https://")):
                raise ValueError(
                    "base_url must start with http:// or https://"
                )

        return value


class DataSourceUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    provider_type: str | None = Field(
        default=None,
        min_length=2,
        max_length=50,
    )

    base_url: str | None = Field(
        default=None,
        max_length=500,
    )

    market: str | None = Field(
        default=None,
        min_length=2,
        max_length=20,
    )

    is_active: bool | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()

            if not value:
                raise ValueError("name cannot be empty.")

        return value

    @field_validator("provider_type")
    @classmethod
    def validate_provider_type(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip().upper()

            allowed_types = {
                "MARKET_DATA",
                "REGULATORY",
                "NEWS",
                "FX",
            }

            if value not in allowed_types:
                raise ValueError("Invalid provider_type.")

        return value

    @field_validator("market")
    @classmethod
    def validate_market(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip().upper()

            allowed_markets = {
                "INDIA",
                "US",
                "GLOBAL",
            }

            if value not in allowed_markets:
                raise ValueError("Invalid market.")

        return value

    @field_validator("base_url")
    @classmethod
    def validate_base_url(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()

            if not value:
                return None

            if not value.startswith(("http://", "https://")):
                raise ValueError(
                    "base_url must start with http:// or https://"
                )

        return value


class DataSourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    provider_type: str
    base_url: str | None
    market: str
    is_active: bool
    created_at: datetime
    updated_at: datetime