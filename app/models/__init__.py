from app.models.crm import Client, ClientNote
from app.models.user import User, UserRole
from app.models.warehouse import RawMaterial, StockOperation, Supplier

__all__ = [
    "Client",
    "ClientNote",
    "RawMaterial",
    "StockOperation",
    "Supplier",
    "User",
    "UserRole",
]
