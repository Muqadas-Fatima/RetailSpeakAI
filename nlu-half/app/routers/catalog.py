"""Read-only catalog endpoints used by the Next.js storefront (M2 Task 3).

The storefront must render the same product ids, names, prices and stock the
order pipeline validates against. These routes query the live ``products``
table; there is no second catalog copy to drift.
"""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import AuthenticatedUser, require_roles
from app.database import get_db
from app.models.db_models import Product
from app.schemas.catalog import CatalogProduct, CatalogProductsResponse

router = APIRouter(prefix="/v1/catalog", tags=["catalog"])


@router.get("/products", response_model=CatalogProductsResponse)
async def list_catalog_products(
    store_id: uuid.UUID = Query(..., description="Store whose catalog should be listed"),
    q: str | None = Query(None, max_length=100, description="Name / Roman-Urdu / alias search"),
    category: str | None = Query(None, max_length=64),
    limit: int = Query(100, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(require_roles("customer", "service", "owner")),
) -> CatalogProductsResponse:
    """Active products for the customer storefront, with real database ids."""
    stmt = select(Product).where(
        Product.store_id == store_id,
        Product.is_active.is_(True),
    )

    if q and q.strip():
        needle = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                Product.name_en.ilike(needle),
                Product.name_ur.ilike(needle),
                Product.name_roman_ur.ilike(needle),
                Product.aliases.ilike(needle),
            )
        )
    if category and category.strip():
        stmt = stmt.where(Product.category == category.strip())

    stmt = stmt.order_by(Product.category, Product.name_en).limit(limit).offset(offset)
    rows = (await db.execute(stmt)).scalars().all()

    return CatalogProductsResponse(
        products=[CatalogProduct.model_validate(row) for row in rows],
        count=len(rows),
    )
