
from fastapi import FastAPI

from backend.routes.inventory import router as inventory_router
from backend.routes.suppliers import router as suppliers_router

app = FastAPI(
    title="OilFlow AI",
    version="1.0.0",
    description="AI-powered Oil and Gas Field Logistics Management System"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to OilFlow AI",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "OilFlow AI"
    }


# Register application modules
app.include_router(inventory_router)
app.include_router(suppliers_router)
