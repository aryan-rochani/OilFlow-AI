
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/suppliers",
    tags=["Suppliers"]
)

# Sample supplier database (temporary in-memory data)
suppliers = [
    {
        "id": 1,
        "supplier_name": "Bharat Oilfield Equipment",
        "equipment_name": "Drilling Pump",
        "quantity_available": 20,
        "location": "Bengaluru",
        "lead_time_days": 3,
        "contact_email": "sales@bharatoilfield.example"
    },
    {
        "id": 2,
        "supplier_name": "PetroTech Supplies",
        "equipment_name": "Drilling Pump",
        "quantity_available": 5,
        "location": "Chennai",
        "lead_time_days": 2,
        "contact_email": "orders@petrotech.example"
    },
    {
        "id": 3,
        "supplier_name": "Industrial Flow Systems",
        "equipment_name": "Industrial Valve",
        "quantity_available": 50,
        "location": "Mumbai",
        "lead_time_days": 4,
        "contact_email": "sales@industrialflow.example"
    },
    {
        "id": 4,
        "supplier_name": "FilterTech Industries",
        "equipment_name": "Oil Filter",
        "quantity_available": 100,
        "location": "Bengaluru",
        "lead_time_days": 1,
        "contact_email": "support@filtertech.example"
    }
]


# Request model for adding a supplier
class SupplierCreate(BaseModel):
    supplier_name: str
    equipment_name: str
    quantity_available: int = Field(ge=0)
    location: str
    lead_time_days: int = Field(ge=0)
    contact_email: str


# Request model for checking supplier availability
class SupplierAvailabilityRequest(BaseModel):
    equipment_name: str
    required_quantity: int = Field(gt=0)


# Get all suppliers
@router.get("/")
def get_suppliers():
    return suppliers


# Add a supplier
@router.post("/")
def add_supplier(supplier: SupplierCreate):
    new_supplier = {
        "id": max(
            [item["id"] for item in suppliers],
            default=0
        ) + 1,
        **supplier.model_dump()
    }

    suppliers.append(new_supplier)

    return {
        "message": "Supplier added successfully",
        "supplier": new_supplier
    }


# Search suppliers by equipment
@router.get("/by-equipment/{equipment_name}")
def get_suppliers_by_equipment(equipment_name: str):

    matching_suppliers = [
        supplier
        for supplier in suppliers
        if supplier["equipment_name"].strip().casefold()
        == equipment_name.strip().casefold()
    ]

    if not matching_suppliers:
        raise HTTPException(
            status_code=404,
            detail="No suppliers found for this equipment"
        )

    return matching_suppliers


# Check supplier availability for a shortage
@router.post("/check-availability")
def check_supplier_availability(
    request: SupplierAvailabilityRequest
):

    matching_suppliers = [
        supplier
        for supplier in suppliers
        if supplier["equipment_name"].strip().casefold()
        == request.equipment_name.strip().casefold()
        and supplier["quantity_available"] > 0
    ]

    # Prioritize suppliers that can fulfil the full requirement.
    matching_suppliers.sort(
        key=lambda supplier: (
            supplier["quantity_available"] < request.required_quantity,
            supplier["lead_time_days"],
            -supplier["quantity_available"]
        )
    )

    results = []

    for supplier in matching_suppliers:
        can_fulfil = (
            supplier["quantity_available"]
            >= request.required_quantity
        )

        results.append({
            **supplier,
            "can_fulfil_full_quantity": can_fulfil
        })

    return {
        "equipment_name": request.equipment_name,
        "required_quantity": request.required_quantity,
        "suppliers_found": len(results),
        "suppliers": results
    }


# Get a supplier by ID
@router.get("/{supplier_id}")
def get_supplier(supplier_id: int):

    for supplier in suppliers:
        if supplier["id"] == supplier_id:
            return supplier

    raise HTTPException(
        status_code=404,
        detail="Supplier not found"
    )
