# Orders Context

- Source files: `app/api/v1/endpoints/orders.py`, `app/services/order_service.py`, `app/repositories/order_repository.py`, `app/models/order.py`, `app/models/order_item.py`, `app/schemas/order.py`, `app/core/enums.py`.
- Order statuses use Spanish persisted values: `pendiente`, `confirmado`, `en_preparacion`, `enviado`, `entregado`, `cancelado`.
- Only customers can create orders; admins can update order status; any authenticated user can list/get according to service-level visibility rules.
- Customer order listing ignores admin-only filters and returns only the current user's orders; admins can filter by status and user ID.
- `create_order()` aggregates duplicate product IDs, locks products through `get_many_for_update()`, rejects inactive/missing/insufficient-stock products, decrements stock, creates items, and commits once.
- `cancel_order()` restores item quantities to product stock and sets status to cancelled; delivered orders and already-cancelled orders cannot be cancelled.
- `update_order_status()` rejects changes from cancelled orders and rejects direct setting to cancelled; use the cancel endpoint for cancellation.
- Relevant tests: `tests/api/test_orders.py` and `tests/services/test_order_service.py`.
