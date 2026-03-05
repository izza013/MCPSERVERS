"""Main MCP server entrypoint."""

from __future__ import annotations

import argparse

from mcp.server.fastmcp import FastMCP

from weather_mcp.services.bedrock import (
    BedrockInsightService,
    BedrockServiceError
)
from weather_mcp.services.weather_api import (
      WeatherApiService,
    WeatherServiceError
    )

mcp = FastMCP("weather-intelligence")
_weather_service: WeatherApiService | None = None


def _get_weather_service() -> WeatherApiService:
    global _weather_service
    if _weather_service is None:
        _weather_service = WeatherApiService()
    return _weather_service


@mcp.tool()
async def get_current_weather(city: str) -> str:
    """Get current weather for a city."""
    try:
        data = await _get_weather_service().get_current_weather(city)
        return (
            f"{data.city}, {data.country}: {data.description}. "
            f"Temp {data.temperature:.1f}°, feels like {data.feels_like:.1f}°, "
            f"humidity {data.humidity}%, wind {data.wind_speed:.1f} m/s."
        )
    except WeatherServiceError as exc:
        return f"Unable to fetch weather right now: {exc}"


@mcp.tool()
async def get_weather_forecast(city: str, periods: int = 8) -> str:
    """Get weather forecast (3-hour periods, default next 24h)."""
    try:
        forecast = await _get_weather_service().get_forecast(city, limit=max(1, min(periods, 16)))
        lines = [f"Forecast for {forecast.city}, {forecast.country}:"]
        for point in forecast.points:
            lines.append(
                f"- {point.timestamp.strftime('%Y-%m-%d %H:%M UTC')}: "
                f"{point.description}, {point.temperature:.1f}°, humidity {point.humidity}%"
            )
        return "\n".join(lines)
    except WeatherServiceError as exc:
        return f"Unable to fetch forecast right now: {exc}"


@mcp.tool()
async def get_weather_insight(city: str, question: str) -> str:
    """Use Bedrock Claude to provide weather advice."""
    try:
        current = await _get_weather_service().get_current_weather(city)
        weather_summary = (
            f"City: {current.city}, {current.country}\n"
            f"Conditions: {current.description}\n"
            f"Temperature: {current.temperature:.1f}\n"
            f"Feels like: {current.feels_like:.1f}\n"
            f"Humidity: {current.humidity}\n"
            f"Wind speed: {current.wind_speed:.1f}"
        )

        insight_service = BedrockInsightService()
        return await insight_service.generate_weather_insight(weather_summary, question)
    except (WeatherServiceError, BedrockServiceError) as exc:
        return f"Unable to generate weather insight: {exc}"


@mcp.resource("weather://current/{city}")
async def current_weather_resource(city: str) -> str:
    return await get_current_weather(city)


@mcp.resource("weather://forecast/{city}")
async def forecast_weather_resource(city: str) -> str:
    return await get_weather_forecast(city)


@mcp.prompt()
def weather_advisor(city: str, activity: str = "commuting") -> str:
    return (
        f"Check weather for {city} and advise user about {activity}. "
        "Highlight clothing, umbrella, and safety suggestions."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Weather MCP server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse", "streamable-http"],
        default="stdio",
        help="Server transport. Use stdio for Claude Desktop, sse/http for local debugging.",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host to bind for sse/streamable-htt p transports.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind for sse/streamable-http transports.",
    )
    args = parser.parse_args()
    mcp.settings.host = args.host
    mcp.settings.port = args.port
    mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
