"""Catalog / owner inventory endpoints (M1 follow-up for M2 Task 3 and M4 Task 2).

DB-backed tests skip automatically when PostgreSQL is not running.
"""
import uuid

import pytest

from app.core.security import AuthenticatedUser
from app.models.db_models import Product
from app.routers.catalog import list_catalog_products
from app.routers.owner import list_owner_products


def customer(sub="catalog-customer"):
    return AuthenticatedUser(sub=sub, role="customer", claims={})


def owner(sub="catalog-owner"):
    return AuthenticatedUser(sub=sub, role="owner", claims={})


async def _add(db, store, **overrides):
    values = {
        "store_id": store.store_id,
        "name_en": "Test Product",
        "unit": "pcs",
        "price": 100,
        "in_stock_qty": 10,
    }
    values.update(overrides)
    product = Product(**values)
    db.add(product)
    await db.commit()
    return product


@pytest.mark.asyncio
async def test_catalog_lists_active_products_with_real_fields(
    db_session, sample_store_and_products
):
    store, products = sample_store_and_products
    await _add(db_session, store, name_en="Discontinued Item", is_active=False)

    response = await list_catalog_products(
        store_id=store.store_id,
        q=None,
        category=None,
        limit=100,
        offset=0,
        db=db_session,
        user=customer(),
    )

    assert response.count == 2
    assert [product.name_en for product in response.products] == [
        "Basmati Rice 1kg",
        "Eggs (Dozen)",
    ]

    rice = next(p for p in response.products if p.product_id == products[0].product_id)
    assert rice.price == 320.0
    assert rice.unit == "kg"
    assert rice.in_stock_qty == 100.0
    assert rice.category == "general"


@pytest.mark.asyncio
async def test_catalog_search_and_category_filters(db_session, sample_store_and_products):
    store, _ = sample_store_and_products

    by_name = await list_catalog_products(
        store_id=store.store_id,
        q="egg",
        category=None,
        limit=100,
        offset=0,
        db=db_session,
        user=customer(),
    )
    assert [p.name_en for p in by_name.products] == ["Eggs (Dozen)"]

    by_category = await list_catalog_products(
        store_id=store.store_id,
        q=None,
        category="general",
        limit=100,
        offset=0,
        db=db_session,
        user=customer(),
    )
    assert by_category.count == 2


@pytest.mark.asyncio
async def test_owner_products_include_inactive_and_low_stock(
    db_session, sample_store_and_products
):
    store, _ = sample_store_and_products
    await _add(db_session, store, name_en="Discontinued Item", is_active=False)
    await _add(
        db_session,
        store,
        name_en="Almost Empty",
        in_stock_qty=1,
        low_stock_threshold=5,
    )

    all_products = await list_owner_products(
        store_id=store.store_id,
        q=None,
        category=None,
        low_stock=False,
        is_active=None,
        limit=100,
        offset=0,
        db=db_session,
        user=owner(),
    )
    assert {p.name_en for p in all_products.products} == {
        "Basmati Rice 1kg",
        "Eggs (Dozen)",
        "Discontinued Item",
        "Almost Empty",
    }

    low_only = await list_owner_products(
        store_id=store.store_id,
        q=None,
        category=None,
        low_stock=True,
        is_active=None,
        limit=100,
        offset=0,
        db=db_session,
        user=owner(),
    )
    assert [p.name_en for p in low_only.products] == ["Almost Empty"]

    inactive_only = await list_owner_products(
        store_id=store.store_id,
        q=None,
        category=None,
        low_stock=False,
        is_active=False,
        limit=100,
        offset=0,
        db=db_session,
        user=owner(),
    )
    assert [p.name_en for p in inactive_only.products] == ["Discontinued Item"]


@pytest.mark.asyncio
async def test_catalog_is_scoped_to_the_requested_store(db_session, sample_store_and_products):
    store, _ = sample_store_and_products

    response = await list_catalog_products(
        store_id=uuid.uuid4(),
        q=None,
        category=None,
        limit=100,
        offset=0,
        db=db_session,
        user=customer(),
    )
    assert response.count == 0
    assert response.products == []
