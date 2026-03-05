"""OpenWeatherMap API service with retry and cache."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Callable
from datetime import datetime, timezone

import httpx

from weather_mcp.config.settings import get_settings
from weather_mcp.models.weather import CurrentWeather, ForecastPoint, ForecastResponse


class WeatherServiceError(Exception):
    """Raised when weather API request fails."""


class WeatherApiService:
    def __init__(self, client_factory: Callable[[], httpx.AsyncClient] | None = None) -> None:
        self.settings = get_settings()
        self._client_factory = client_factory or self._default_client_factory
        self._cache: dict[str, tuple[float, object]] = {}

    def _default_client_factory(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(timeout=10.0)

    def _cache_get(self, key: str) -> object | None:
        entry = self._cache.get(key)
        if not entry:
            return None
        expires_at, value = entry
        if expires_at < time.time():
            self._cache.pop(key, None)
            return None
        return value

    def _cache_set(self, key: str, value: object) -> None:
        self._cache[key] = (time.time() + self.settings.cache_ttl_seconds, value)

    async def _request(self, endpoint: str, params: dict[str, str]) -> dict:
        query = {
            **params,
            "appid": self.settings.openweather_api_key,
            "units": self.settings.weather_units,
        }
        url = f"{self.settings.openweather_base_url}/{endpoint}"

        last_error: Exception | None = None
        for attempt in range(3):
            try:
                async with self._client_factory() as client:
                    response = await client.get(url, params=query)
                response.raise_for_status()
                return response.json()
            except (httpx.RequestError, httpx.HTTPStatusError) as exc:
                last_error = exc
                await asyncio.sleep(0.2 * (2**attempt))

        raise WeatherServiceError(f"Weather API request failed: {last_error}")

    async def get_current_weather(self, city: str) -> CurrentWeather:
        cache_key = f"current:{city.lower()}"
        cached = self._cache_get(cache_key)
        if isinstance(cached, CurrentWeather):
            return cached

        payload = await self._request("weather", {"q": city})
        model = CurrentWeather(
            city=payload["name"],
            country=payload["sys"]["country"],
            description=payload["weather"][0]["description"],
            temperature=float(payload["main"]["temp"]),
            feels_like=float(payload["main"]["feels_like"]),
            humidity=int(payload["main"]["humidity"]),
            wind_speed=float(payload["wind"]["speed"]),
            observed_at=datetime.fromtimestamp(payload["dt"], tz=timezone.utc),
        )
        self._cache_set(cache_key, model)
        return model

    async def get_forecast(self, city: str, limit: int = 8) -> ForecastResponse:
        cache_key = f"forecast:{city.lower()}:{limit}"
        cached = self._cache_get(cache_key)
        if isinstance(cached, ForecastResponse):
            return cached

        payload = await self._request("forecast", {"q": city})
        points = [
            ForecastPoint(
                timestamp=datetime.fromtimestamp(item["dt"], tz=timezone.utc),
                description=item["weather"][0]["description"],
                temperature=float(item["main"]["temp"]),
                humidity=int(item["main"]["humidity"]),
                wind_speed=float(item["wind"]["speed"]),
            )
            for item in payload["list"][:limit]
        ]

        model = ForecastResponse(
            city=payload["city"]["name"],
            country=payload["city"]["country"],
            points=points,
        )
        self._cache_set(cache_key, model)
        return model
