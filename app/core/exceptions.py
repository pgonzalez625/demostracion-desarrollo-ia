class AppException(Exception):
    """Excepción base de la aplicación."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(AppException):
    """Recurso no encontrado."""

    def __init__(self, message: str = "Recurso no encontrado") -> None:
        super().__init__(message=message, status_code=404)


class UnauthorizedError(AppException):
    """Acceso no autorizado."""

    def __init__(self, message: str = "No autorizado") -> None:
        super().__init__(message=message, status_code=401)


class ForbiddenError(AppException):
    """Acceso prohibido."""

    def __init__(self, message: str = "Acceso prohibido") -> None:
        super().__init__(message=message, status_code=403)
