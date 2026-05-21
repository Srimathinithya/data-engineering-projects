from pydantic import BaseModel, Field, field_validator
from datetime import date
from typing import Optional

class RatePayload(BaseModel):
    hotel_name: str = Field(..., min_length=2)
    price: float = Field(..., gt=0.0, description="Rate must be a positive decimal number")
    currency: str = Field(default="USD")
    date: date
    room_type: str = Field(default="Standard")
    inventory_count: int = Field(default=5, ge=0)

    @field_validator("hotel_name", mode="before")
    def clean_hotel_name(cls, value: str) -> str:
        if not isinstance(value, str):
            raise ValueError("Hotel name must be a string")
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Hotel name must be at least 2 characters long")
        return cleaned

    @field_validator("currency", mode="before")
    def clean_currency(cls, value: str) -> str:
        return value.strip().upper()
