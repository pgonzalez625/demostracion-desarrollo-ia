from sqlalchemy.orm import Session

from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductPartialUpdate, ProductUpdate


class ProductNotFoundError(Exception):
    pass


class ProductService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.products = ProductRepository(db)

    def create_product(self, product_create: ProductCreate) -> Product:
        product = Product(**product_create.model_dump())
        created_product = self.products.create(product)
        self.db.commit()
        return created_product

    def list_products(self, skip: int = 0, limit: int = 100) -> list[Product]:
        return self.products.list(skip=skip, limit=limit)

    def get_product(self, product_id: int) -> Product:
        product = self.products.get_by_id(product_id)
        if product is None:
            raise ProductNotFoundError
        return product

    def update_product(
        self,
        product_id: int,
        product_update: ProductUpdate | ProductPartialUpdate,
        partial: bool = False,
    ) -> Product:
        product = self.products.get_by_id(product_id, include_inactive=True)
        if product is None:
            raise ProductNotFoundError

        data = product_update.model_dump(exclude_unset=partial)
        updated_product = self.products.update(product, data)
        self.db.commit()
        return updated_product

    def deactivate_product(self, product_id: int) -> Product:
        product = self.products.get_by_id(product_id, include_inactive=True)
        if product is None:
            raise ProductNotFoundError
        deactivated_product = self.products.soft_delete(product)
        self.db.commit()
        return deactivated_product
