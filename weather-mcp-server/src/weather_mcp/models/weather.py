"""Data models for weather responses."""

from datetime import datetime
from pydantic import BaseModel, Field


class CurrentWeather(BaseModel):
    city: str
    country: str
    description: str
    temperature: float = Field(description="Current temperature")
    feels_like: float
    humidity: int
    wind_speed: float
    observed_at: datetime


class ForecastPoint(BaseModel):
    timestamp: datetime
    description: str
    temperature: float
    humidity: int
    wind_speed: float


class ForecastResponse(BaseModel):
    city: str
    country: str
    points: list[ForecastPoint]
