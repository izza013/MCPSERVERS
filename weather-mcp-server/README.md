# Weather Intelligence Assistant MCP Server

Clean and simple starter MCP server with:
- OpenWeatherMap tools
- Optional AWS Bedrock insight tool
- MCP tools/resources/prompts
- Basic tests and examples

## Project layout

```
weather-mcp-server/
  src/weather_mcp/
  tests/
  examples/
  requirements.txt
  .env.example
```

## Quick start

```bash
cd weather-mcp-server
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
copy .env.example .env
```

Set your keys in `.env`, then run:

```bash
python -m weather_mcp.server
```

## Claude Desktop config

```json
{
  "mcpServers": {
    "weather-intelligence": {
      "command": "python",
      "args": ["-m", "weather_mcp.server"],
      "cwd": "C:/Users/izza.s/slack_bot/weather-mcp-server/src"
    }
  }
}
```

## Tests

```bash
pytest tests -v
```
