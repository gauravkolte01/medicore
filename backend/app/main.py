"""
MediCore Pharmacy Management System
FastAPI Application Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import get_settings
from app.routes import (
    auth_router,
    users_router,
    medicines_router,
    customers_router,
    suppliers_router,
    purchases_router,
    sales_router,
    reports_router
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    print("🚀 MediCore Pharmacy Management System Starting...")
    print(f"📦 Database: {settings.DATABASE_URL.split('@')[1] if '@' in settings.DATABASE_URL else 'configured'}")
    yield
    # Shutdown
    print("👋 MediCore Shutting Down...")


# Create FastAPI application
app = FastAPI(
    title="MediCore Pharmacy Management System",
    description="""
## A comprehensive pharmacy management solution

### Features:
- 🔐 **Authentication**: JWT-based secure login for Admin and Pharmacist roles
- 👥 **User Management**: Admin can create, update, and manage pharmacist accounts
- 💊 **Medicine Management**: Full CRUD operations for medicines inventory
- 📦 **Inventory Tracking**: Real-time stock updates, low-stock and expiry alerts
- 🛒 **Sales & Billing**: Create invoices, manage transactions
- 📊 **Reports**: Sales, inventory, and expiry reports (Admin only)

### User Roles:
- **Admin**: Full system access, can manage users and view reports
- **Pharmacist**: Can manage medicines, sales, and view alerts
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(medicines_router)
app.include_router(customers_router)
app.include_router(suppliers_router)
app.include_router(purchases_router)
app.include_router(sales_router)
app.include_router(reports_router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint - API health check."""
    return {
        "message": "Welcome to MediCore Pharmacy Management System",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "healthy"
    }


@app.get("/api/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "MediCore API"}
