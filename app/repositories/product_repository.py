from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.product import Product


class ProductRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, product: Product) -> Product:
        self.db.add(product)
        self.db.flush()
        self.db.refresh(product)
        return product

    def get_by_id(self, product_id: int, include_inactive: bool = False) -> Product | None:
        statement = select(Product).where(Product.id == product_id)
        if not include_inactive:
            statement = statement.where(Product.is_active.is_(True))
        return self.db.scalar(statement)

    def list(
        self,
        skip: int = 0,
        limit: int = 100,
        include_inactive: bool = False,
    ) -> list[Product]:
        statement = select(Product).offset(skip).limit(limit).order_by(Product.id)
        if not include_inactive:
            statement = statement.where(Product.is_active.is_(True))
        return list(self.db.scalars(statement).all())

    def update(self, product: Product, data: dict[str, object]) -> Product:
        for field, value in data.items():
            setattr(product, field, value)
        self.db.flush()
        self.db.refresh(product)
        return product

    def get_many_for_update(self, product_ids: list[int]) -> list[Product]:
        statement = select(Product).where(Product.id.in_(product_ids)).with_for_update()
        return list(self.db.scalars(statement).all())

    def soft_delete(self, product: Product) -> Product:
        product.is_active = False
        self.db.flush()
        self.db.refresh(product)
        return product
