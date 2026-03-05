# Architecture

## Layers
- `server.py`: MCP tool/resource/prompt wiring
- `services/weather_api.py`: external weather API calls, retry, caching
- `services/bedrock.py`: optional AI insight generation
- `models/weather.py`: typed response models
- `config/settings.py`: environment-based configuration

## Data flow
1. MCP client calls a tool.
2. Tool validates input and calls a service.
3. Service fetches/parses external data.
4. Tool returns plain text response.
