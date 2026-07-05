from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field
from typing import Optional, Literal

app = FastAPI(
    title="Logistics Management API",
    version="1.0.0"
)

# ==========================
# DATABASE GIẢ LẬP
# ==========================

carriers = [
    {
        "id": 1,
        "code": "GHN",
        "name": "Giao Hang Nhanh",
        "max_weight_capacity": 5000,
        "status": "ACTIVE"
    },
    {
        "id": 2,
        "code": "GHTK",
        "name": "Giao Hang Tiet Kiem",
        "max_weight_capacity": 3000,
        "status": "ACTIVE"
    },
    {
        "id": 3,
        "code": "VTP",
        "name": "Viettel Post",
        "max_weight_capacity": 10000,
        "status": "SUSPENDED"
    }
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]

# ==========================
# SCHEMA
# ==========================

class CarrierSchema(BaseModel):
    code: str
    name: str = Field(..., min_length=3)
    max_weight_capacity: int = Field(..., gt=0)
    status: Literal["ACTIVE", "INACTIVE", "SUSPENDED"]


class ShipmentSchema(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int = Field(..., gt=0)
    dispatch_date: str
    shift: Literal["MORNING", "AFTERNOON", "NIGHT"]


# ==========================
# HÀM HỖ TRỢ
# ==========================

def find_carrier(carrier_id: int):
    for carrier in carriers:
        if carrier["id"] == carrier_id:
            return carrier
    return None


# ==========================
# CRUD CARRIER
# ==========================

@app.post("/carriers", status_code=status.HTTP_201_CREATED)
def create_carrier(carrier: CarrierSchema):

    for item in carriers:
        if item["code"].lower() == carrier.code.lower():
            raise HTTPException(
                status_code=400,
                detail="Carrier code already exists"
            )

    new_carrier = carrier.model_dump()
    new_carrier["id"] = len(carriers) + 1

    carriers.append(new_carrier)

    return {
        "message": "Carrier created successfully",
        "data": new_carrier
    }


@app.get("/carriers")
def get_carriers(
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    min_weight: Optional[int] = Query(None, ge=0)
):

    results = carriers

    if keyword:
        keyword = keyword.lower()
        results = [
            c for c in results
            if keyword in c["code"].lower()
            or keyword in c["name"].lower()
        ]

    if status:
        results = [
            c for c in results
            if c["status"] == status
        ]

    if min_weight is not None:
        results = [
            c for c in results
            if c["max_weight_capacity"] >= min_weight
        ]

    return results


@app.get("/carriers/{carrier_id}")
def get_carrier(carrier_id: int):

    carrier = find_carrier(carrier_id)

    if carrier is None:
        raise HTTPException(
            status_code=404,
            detail="Carrier not found"
        )

    return carrier


@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id: int, carrier_update: CarrierSchema):

    carrier = find_carrier(carrier_id)

    if carrier is None:
        raise HTTPException(
            status_code=404,
            detail="Carrier not found"
        )

    for item in carriers:
        if (
            item["id"] != carrier_id
            and item["code"].lower() == carrier_update.code.lower()
        ):
            raise HTTPException(
                status_code=400,
                detail="Carrier code already exists"
            )

    carrier.update(carrier_update.model_dump())

    return {
        "message": "Carrier updated successfully",
        "data": carrier
    }


@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id: int):

    carrier = find_carrier(carrier_id)

    if carrier is None:
        raise HTTPException(
            status_code=404,
            detail="Carrier not found"
        )

    carriers.remove(carrier)

    return {
        "message": "Carrier deleted successfully"
    }


# ==========================
# SHIPMENT
# ==========================

@app.post("/shipments", status_code=status.HTTP_201_CREATED)
def create_shipment(shipment: ShipmentSchema):

    carrier = find_carrier(shipment.carrier_id)

    if carrier is None:
        raise HTTPException(
            status_code=404,
            detail="Carrier not found"
        )

    if carrier["status"] != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Carrier is not active"
        )

    if shipment.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(
            status_code=400,
            detail="Shipment weight exceeds carrier capacity"
        )

    for item in shipments:
        if (
            item["carrier_id"] == shipment.carrier_id
            and item["dispatch_date"] == shipment.dispatch_date
            and item["shift"] == shipment.shift
        ):
            raise HTTPException(
                status_code=400,
                detail="Carrier already has a shipment in this shift"
            )

    new_shipment = shipment.model_dump()
    new_shipment["id"] = len(shipments) + 1

    shipments.append(new_shipment)

    return {
        "message": "Shipment created successfully",
        "data": new_shipment
    }


@app.get("/shipments")
def get_shipments():
    return shipments