from sqlalchemy.orm import Session

from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate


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
