"""Catalog read contracts for the storefront and owner inventory pages.

These are deliberately the *same* rows the order pipeline validates against,
so the browser never has to guess product ids, names or prices from demo JSON.
Prices and quantities are exposed as floats (the DB stores NUMERIC) to match
the order/line JSON contract the frontend already consumes.
"""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CatalogProduct(BaseModel):
    """One active product as shown in the customer storefront."""

    model_config = ConfigDict(from_attributes=True)

    product_id: UUID
    name_en: str
    name_ur: str | None = None
    name_roman_ur: str | None = None
    category: str = "general"
    unit: str
    price: float
    in_stock_qty: float
    max_order_qty: float | None = None
    is_active: bool = True
    image_url: str | None = None


class CatalogProductsResponse(BaseModel):
    products: list[CatalogProduct] = Field(default_factory=list)
    count: int


class OwnerProduct(CatalogProduct):
    """Owner inventory view: adds cost-to-serve fields and timestamps."""

    aliases: str | None = None
    low_stock_threshold: float = 5
    updated_at: datetime | None = None


class OwnerProductsResponse(BaseModel):
    products: list[OwnerProduct] = Field(default_factory=list)
    count: int
