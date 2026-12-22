"""Validate data before any asset or provider work."""

import re
from pathlib import Path, PureWindowsPath
from typing import Annotated

import yaml
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, field_validator


def safe_id(value: str) -> str:
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", value):
        raise ValueError("use 1-64 lowercase letters, digits, _ or -, starting with a letter or digit")
    if PureWindowsPath(value).is_reserved():
        raise ValueError("choose a non-reserved filename")
    return value


Identifier = Annotated[str, AfterValidator(safe_id)]
Locale = Annotated[str, Field(pattern=r"^[a-zA-Z]{2,3}(-[a-zA-Z0-9]{2,8})*$")]


class BriefModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, str_min_length=1)


class Market(BriefModel):
    region: str
    locale: Locale
    language: str | None = None


class Product(BriefModel):
    id: Identifier
    name: str
    description: str
    visual_style: str | None = None
    asset: str | None = None
    labels: dict[Locale, str] = Field(default_factory=dict)

    @field_validator("asset")
    @classmethod
    def relative_asset(cls, value: str | None) -> str | None:
        if value is not None:
            for part in value.split("/"):
                if (not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", part)
                        or part.endswith(".") or PureWindowsPath(part).is_reserved()):
                    raise ValueError("use a relative asset path such as citrus/hero.png")
        return value


class Campaign(BriefModel):
    savia: bool = False
    campaign_id: Identifier
    market: Market
    audience: str
    message: dict[Locale, str]
    products: list[Product] = Field(min_length=2)

    @field_validator("message")
    @classmethod
    def require_english(cls, messages: dict[str, str]) -> dict[str, str]:
        if "en" not in messages:
            raise ValueError("include an English message under message.en")
        return messages

    @field_validator("products")
    @classmethod
    def unique_ids(cls, products: list[Product]) -> list[Product]:
        seen = set()
        for product in products:
            if product.id in seen:
                raise ValueError(f"duplicate product ID '{product.id}' — use distinct IDs")
            seen.add(product.id)
        return products


def load_brief(path: Path) -> Campaign:
    return Campaign.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
