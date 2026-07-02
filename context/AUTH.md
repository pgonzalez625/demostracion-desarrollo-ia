# Auth And Users Context

- Source files: `app/api/v1/endpoints/auth.py`, `app/api/v1/endpoints/users.py`, `app/api/deps.py`, `app/services/auth_service.py`, `app/services/user_service.py`, `app/repositories/user_repository.py`, `app/models/user.py`, `app/schemas/auth.py`, `app/schemas/user.py`, `app/core/security.py`.
- Users have roles from `UserRole`: `admin` and `cliente`; the customer enum value is Spanish even though the Python name is `CUSTOMER`.
- Registration endpoint `POST /auth/register` always creates active customers; admin creation is not exposed through the current API.
- Login returns a JWT bearer token with `sub`, `role`, `iat`, and `exp`; current-user loading re-reads the user from the database and rejects missing/inactive users.
- Admin-only access uses `require_admin`; customer-only access uses `require_customer`; token parsing and inactive-user rejection live in `get_current_user`.
- User listing/detail routes under `/users` are admin-only and return `UserRead`.
- Passwords must go through `hash_password` and `verify_password`; never set or compare `password_hash` manually outside service/repository setup code.
- Relevant tests: `tests/api/test_auth.py`, `tests/api/test_users.py`, plus shared error behavior in `tests/api/test_errors.py`.
