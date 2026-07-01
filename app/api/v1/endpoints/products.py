from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, require_admin
from app.models.user import User
from app.schemas.product import ProductCreate, ProductRead
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["products"])
DbSession = Annotated[Session, Depends(get_db_session)]
AdminUser = Annotated[User, Depends(require_admin)]


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(product_create: ProductCreate, db: DbSession, _admin: AdminUser) -> ProductRead:
    product = ProductService(db).create_product(product_create)
    return ProductRead.model_validate(product)
