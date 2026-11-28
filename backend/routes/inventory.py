
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/inventory",
    tags=["Inventory"]
)

# Temporary sample inventory data
inventory = [
    {
        "id": 1,
        "equipment_name": "Drilling Pump",
        "quantity_available": 3,
        "location": "Well A"
    },
    {
        "id": 2,
        "equipment_name": "Industrial Valve",
        "quantity_available": 10,
        "location": "Well A"
    },
    {
        "id": 3,
        "equipment_name": "Oil Filter",
        "quantity_available": 8,
        "location": "Well B"
    }
]


# Request model for adding inventory
class InventoryItem(BaseModel):
    equipment_name: str
    quantity_available: int = Field(ge=0)
    location: str


# Request model for shortage detection
class ShortageCheckRequest(BaseModel):
    equipment_name: str
    required_quantity: int = Field(gt=0)
    location: str


# Get all inventory
@router.get("/")
def get_inventory():
    return inventory


# Get inventory by ID
@router.get("/{item_id}")
def get_inventory_item(item_id: int):
    for item in inventory:
        if item["id"] == item_id:
            return item

    raise HTTPException(
        status_code=404,
        detail="Inventory item not found"
    )


# Add new inventory
@router.post("/")
def add_inventory_item(item: InventoryItem):
    new_item = {
        "id": max(
            [entry["id"] for entry in inventory],
            default=0
        ) + 1,
        **item.model_dump()
    }

    inventory.append(new_item)

    return {
        "message": "Inventory item added successfully",
        "item": new_item
    }


# Check equipment shortage
@router.post("/check-shortage")
def check_shortage(request: ShortageCheckRequest):

    available_quantity = sum(
        item["quantity_available"]
        for item in inventory
        if item["equipment_name"].strip().casefold()
        == request.equipment_name.strip().casefold()
        and item["location"].strip().casefold()
        == request.location.strip().casefold()
    )

    shortage_quantity = max(
        0,
        request.required_quantity - available_quantity
    )

    status = (
        "SHORTAGE"
        if shortage_quantity > 0
        else "SUFFICIENT"
    )

    return {
        "equipment_name": request.equipment_name,
        "location": request.location,
        "required_quantity": request.required_quantity,
        "available_quantity": available_quantity,
        "shortage_quantity": shortage_quantity,
        "status": status
    }
