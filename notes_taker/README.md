# Notes Taker MCP Server

A clean, simple Model Context Protocol (MCP) server for creating and editing notes using Python and fastmcp.

## Features

- **Create Notes**: Create new markdown notes with automatic timestamps
- **Edit Notes**: Update existing notes with new content
- **File-Based Storage**: Notes are stored as markdown files in your home directory
- **Clean Code**: Follows Python best practices with type hints, docstrings, and proper error handling
- **FastMCP**: Built with fastmcp for a simple, decorator-based API

## Installation

```bash
# Install fastmcp
uv pip install fastmcp

# Or install the project with dependencies
uv pip install -e .
```

## Usage

### Running the Server

```bash
python server.py
```

The server will store notes in `~/notes/` by default.

### Available Tools

#### 1. create_note
Create a new note with the specified name and content.

**Parameters:**
- `name` (string): Name of the note
- `content` (string): Content to write to the note

**Example:**
```json
{
  "name": "My First Note",
  "content": "This is the content of my first note."
}
```

#### 2. edit_note
Edit an existing note by replacing its content.

**Parameters:**
- `name` (string): Name of the note to edit
- `content` (string): New content for the note

**Example:**
```json
{
  "name": "My First Note",
  "content": "This is the updated content."
}
```

## Configuration

To use this MCP server with Claude Desktop, add it to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "notes-taker": {
      "command": "python",
      "args": ["/path/to/notes_taker/server.py"]
    }
  }
}
```

Or if installed via pip:

```json
{
  "mcpServers": {
    "notes-taker": {
      "command": "notes-taker"
    }
  }
}
```

## Architecture

The server follows clean code principles:

- **Separation of Concerns**: `NotesManager` class handles all note operations
- **Type Safety**: Full type hints throughout the codebase
- **Error Handling**: Proper exception handling with meaningful error messages
- **Documentation**: Comprehensive docstrings for all functions and classes
- **Single Responsibility**: Each function has a clear, single purpose
- **Decorator-Based API**: Uses fastmcp's `@mcp.tool()` decorator for simple tool registration

## Requirements

- Python 3.10 or higher
- fastmcp library

## License

MIT
