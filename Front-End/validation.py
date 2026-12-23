from typing import Literal
from pydantic import BaseModel, Field, ValidationError

TRAFFIC_LEVELS = ["Low", "Moderate", "High", "Severe"]
VEHICLE_TYPES = ["Bicycle", "Bike", "Electric Scooter", "Scooter"]
PICKUP_ZONES = ["CBD", "Commercial", "Industrial", "Residential", "Suburban"]


class DeliveryInput(BaseModel):
    Preparation_Time_Min: float = Field(..., gt=0, le=300)
    Road_Distance_km: float = Field(..., gt=0, le=200)
    Traffic_Level: Literal["Low", "Moderate", "High", "Severe"]
    Vehicle_Type: Literal["Bicycle", "Bike", "Electric Scooter", "Scooter"]
    Pickup_Zone: Literal["CBD", "Commercial", "Industrial", "Residential", "Suburban"]


def validate_delivery_input(
    preparation_time_min: float,
    road_distance_km: float,
    traffic_level: str,
    vehicle_type: str,
    pickup_zone: str,
) -> DeliveryInput:
    return DeliveryInput(
        Preparation_Time_Min=preparation_time_min,
        Road_Distance_km=road_distance_km,
        Traffic_Level=traffic_level,
        Vehicle_Type=vehicle_type,
        Pickup_Zone=pickup_zone,
    )
