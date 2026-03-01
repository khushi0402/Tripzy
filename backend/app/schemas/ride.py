from pydantic import BaseModel
from datetime import datetime


class RideCreate(BaseModel):
    pickup_location: str
    drop_location: str


class RideResponse(BaseModel):
    id: int
    passenger_id: int
    driver_id: int | None
    pickup_location: str
    drop_location: str
    status: str
    created_at: datetime

    class Config:
        orm_mode = True