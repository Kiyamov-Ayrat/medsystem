from fastapi import APIRouter

from app.api.v1.endpoints import client, company_profile, stock_operations, supplier, warehouse

api_router = APIRouter()

api_router.include_router(warehouse.router, prefix="/warehouse", tags=["warehouse"])
api_router.include_router(supplier.router, prefix="/warehouse", tags=["supplier"])
api_router.include_router(stock_operations.router, prefix="/warehouse", tags=["stock_operations"])
api_router.include_router(client.router, prefix="/crm", tags=["crm"])
api_router.include_router(company_profile.router, prefix="/company-profile", tags=["company-profile"])
