# Google Calendar MCP Server

A clean, feature-rich MCP server for managing Google Calendar events using Python and fastmcp.

## Features

- **Add Event**: Create new calendar events with details
- **Edit Event**: Update existing calendar events
- **Delete Event**: Remove calendar events
- **List Events**: View events in a date range
- **Today's Events**: Quick overview of today's schedule
- **Search Events**: Find events by keyword
- **Pacific Time**: All times in PST/PDT timezone
- **Clean Code**: Type hints, docstrings, and error handling

## Setup

1. **Install dependencies**:
   ```bash
   uv pip install -e .
   ```

2. **Get Google Calendar API credentials**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select existing one
   - Enable the Google Calendar API
   - Create OAuth 2.0 credentials (Desktop app)
   - Download the credentials and save as `credentials.json` in this directory

3. **Run the server**:
   ```bash
   python server.py
   ```

4. **First run**: You'll be prompted to authenticate via browser. The token will be saved to `token.pickle` for future use.

## Usage

### Add Event
```python
add_event(
    summary="Team Meeting",
    start_time="2026-03-15T10:00:00",
    end_time="2026-03-15T11:00:00",
    description="Weekly team sync",
    location="Conference Room A"
)
```

### Edit Event
```python
edit_event(
    event_id="abc123...",
    summary="Updated Meeting Title",
    start_time="2026-03-15T14:00:00"
)
```

### Delete Event
```python
delete_event(event_id="abc123...")
```

### List Events in Date Range
```python
list_events(
    start_date="2026-03-15T00:00:00",
    end_date="2026-03-20T23:59:59",
    max_results=50
)
```

### Get Today's Events
```python
get_today_events()
# Returns all events scheduled for today
```

### Search Events by Keyword
```python
search_events(
    query="team meeting",
    max_results=20
)
# Searches in event titles and descriptions
```

## Available Tools

| Tool | Description | Parameters |
|------|-------------|------------|
| `add_event` | Create a new calendar event | summary, start_time, end_time, description, location |
| `edit_event` | Update an existing event | event_id, summary, start_time, end_time, description, location |
| `delete_event` | Remove an event | event_id |
| `list_events` | List events in date range | start_date, end_date, max_results |
| `get_today_events` | Get today's schedule | (none) |
| `search_events` | Find events by keyword | query, max_results |

## Time Format

**Timezone**: All times are in **Pacific Time (PST/PDT)** - `America/Los_Angeles`

**Format**: ISO 8601 format: `YYYY-MM-DDTHH:MM:SS`

**Examples**:
- `2026-03-15T10:00:00` = March 15, 2026 at 10:00 AM PST
- `2026-03-15T17:00:00` = March 15, 2026 at 5:00 PM PST

## Architecture

The server follows Python best practices:

- **Type Safety**: Full type hints throughout the codebase
- **Error Handling**: Proper exception handling with meaningful error messages
- **Documentation**: Comprehensive Google-style docstrings for all functions
- **Configuration**: Centralized constants (SCOPES, TIMEZONE, file paths)
- **Clean Returns**: Structured dictionary responses with consistent format
- **Decorator-Based API**: Uses fastmcp's `@mcp.tool()` decorator for simple tool registration
- **OAuth 2.0**: Secure authentication with token caching

## Requirements

- Python 3.10 or higher
- fastmcp >= 3.0.0
- google-api-python-client >= 2.100.0
- google-auth-httplib2 >= 0.2.0
- google-auth-oauthlib >= 1.2.0

## License

MIT
