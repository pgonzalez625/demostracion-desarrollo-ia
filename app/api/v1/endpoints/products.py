from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, require_admin
from app.models.user import User
from app.schemas.product import ProductCreate, ProductPartialUpdate, ProductRead, ProductUpdate
from app.services.product_service import ProductNotFoundError, ProductService

router = APIRouter(prefix="/products", tags=["products"])
DbSession = Annotated[Session, Depends(get_db_session)]
AdminUser = Annotated[User, Depends(require_admin)]


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(product_create: ProductCreate, db: DbSession, _admin: AdminUser) -> ProductRead:
    product = ProductService(db).create_product(product_create)
    return ProductRead.model_validate(product)


@router.get("", response_model=list[ProductRead])
def list_products(
    db: DbSession,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
) -> list[ProductRead]:
    products = ProductService(db).list_products(skip=skip, limit=limit)
    return [ProductRead.model_validate(product) for product in products]


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, db: DbSession) -> ProductRead:
    try:
        product = ProductService(db).get_product(product_id)
    except ProductNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        ) from exc
    return ProductRead.model_validate(product)


@router.put("/{product_id}", response_model=ProductRead)
def update_product(
    product_id: int,
    product_update: ProductUpdate,
    db: DbSession,
    _admin: AdminUser,
) -> ProductRead:
    try:
        product = ProductService(db).update_product(product_id, product_update)
    except ProductNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        ) from exc
    return ProductRead.model_validate(product)


@router.patch("/{product_id}", response_model=ProductRead)
def partially_update_product(
    product_id: int,
    product_update: ProductPartialUpdate,
    db: DbSession,
    _admin: AdminUser,
) -> ProductRead:
    try:
        product = ProductService(db).update_product(product_id, product_update, partial=True)
    except ProductNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        ) from exc
    return ProductRead.model_validate(product)


@router.delete("/{product_id}", response_model=ProductRead)
def delete_product(product_id: int, db: DbSession, _admin: AdminUser) -> ProductRead:
    try:
        product = ProductService(db).deactivate_product(product_id)
    except ProductNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        ) from exc
    return ProductRead.model_validate(product)
