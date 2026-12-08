"""Owner inventory reads (M4 Task 2).

Unlike the customer catalog, this view includes inactive products and the
low-stock threshold so the owner dashboard can show what actually needs
restocking. It is the only new owner endpoint M4 needs for the inventory
page; order history is already served by ``GET /v1/orders`` with an owner
token.
"""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import AuthenticatedUser, require_roles
from app.database import get_db
from app.models.db_models import Product
from app.schemas.catalog import OwnerProduct, OwnerProductsResponse

router = APIRouter(prefix="/v1/owner", tags=["owner"])


@router.get("/products", response_model=OwnerProductsResponse)
async def list_owner_products(
    store_id: uuid.UUID = Query(..., description="Store whose inventory should be listed"),
    q: str | None = Query(None, max_length=100, description="Name / Roman-Urdu / alias search"),
    category: str | None = Query(None, max_length=64),
    low_stock: bool = Query(False, description="Only products at or below the low-stock threshold"),
    is_active: bool | None = Query(None, description="Filter by active/inactive; omit for all"),
    limit: int = Query(100, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(require_roles("owner")),
) -> OwnerProductsResponse:
    """Full inventory view for the owner dashboard."""
    stmt = select(Product).where(Product.store_id == store_id)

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
    if is_active is not None:
        stmt = stmt.where(Product.is_active.is_(is_active))
    if low_stock:
        stmt = stmt.where(Product.in_stock_qty <= Product.low_stock_threshold)

    stmt = stmt.order_by(Product.category, Product.name_en).limit(limit).offset(offset)
    rows = (await db.execute(stmt)).scalars().all()

    return OwnerProductsResponse(
        products=[OwnerProduct.model_validate(row) for row in rows],
        count=len(rows),
    )
