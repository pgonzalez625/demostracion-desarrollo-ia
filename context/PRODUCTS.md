# Products Context

- Source files: `app/api/v1/endpoints/products.py`, `app/services/product_service.py`, `app/repositories/product_repository.py`, `app/models/product.py`, `app/schemas/product.py`.
- Public product reads are available through `GET /products` and `GET /products/{product_id}`; create/update/delete routes require admin.
- Product delete is a soft delete: `ProductService.deactivate_product()` marks `is_active` false through the repository rather than removing the row.
- Normal product reads exclude inactive products unless repository calls explicitly pass `include_inactive=True` for admin updates/deactivation.
- Product fields include `name`, optional `description`, `price` as `Numeric(12, 2)`, `stock`, `is_active`, and timestamps.
- Order creation depends on active products and sufficient stock; changing stock or active semantics can break order tests.
- Relevant tests: `tests/api/test_products.py` and order tests that create or consume products.
