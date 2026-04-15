"""
Routes Package
Exports all API routers.
"""
from app.routes.auth import router as auth_router
from app.routes.users import router as users_router
from app.routes.medicines import router as medicines_router
from app.routes.customers import router as customers_router
from app.routes.suppliers import router as suppliers_router
from app.routes.purchases import router as purchases_router
from app.routes.sales import router as sales_router
from app.routes.reports import router as reports_router

__all__ = [
    "auth_router",
    "users_router",
    "medicines_router",
    "customers_router",
    "suppliers_router",
    "purchases_router",
    "sales_router",
    "reports_router"
]
