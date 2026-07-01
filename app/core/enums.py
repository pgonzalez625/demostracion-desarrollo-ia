from enum import StrEnum


class UserRole(StrEnum):
    ADMIN = "admin"
    CUSTOMER = "cliente"


class OrderStatus(StrEnum):
    PENDING = "pendiente"
    CONFIRMED = "confirmado"
    PREPARING = "en_preparacion"
    SENT = "enviado"
    DELIVERED = "entregado"
    CANCELLED = "cancelado"
