"""
Notes Taker MCP Server

A simple Model Context Protocol server for creating and editing notes.
Provides tools for note management with file-based storage using fastmcp.
"""

from datetime import datetime
from pathlib import Path
from typing import Any

from fastmcp import FastMCP


# Configuration
NOTES_DIR = Path.home() / "notes"
NOTES_DIR.mkdir(parents=True, exist_ok=True)


# Initialize FastMCP server
mcp = FastMCP("notes-taker")


class NotesManager:
    """Manages note operations with file-based storage."""

    def __init__(self, notes_dir: Path) -> None:
        """
        Initialize the notes manager.

        Args:
            notes_dir: Directory path where notes will be stored
        """
        self.notes_dir = notes_dir
        self.notes_dir.mkdir(parents=True, exist_ok=True)

    def _get_note_path(self, note_name: str) -> Path:
        """
        Get the full path for a note file.

        Args:
            note_name: Name of the note

        Returns:
            Path object for the note file
        """
        safe_name = "".join(c for c in note_name if c.isalnum() or c in (" ", "-", "_"))
        return self.notes_dir / f"{safe_name}.md"

    def create_note(self, name: str, content: str) -> dict[str, Any]:
        """
        Create a new note with the given name and content.

        Args:
            name: Name of the note
            content: Content to write to the note

        Returns:
            Dictionary with operation result

        Raises:
            FileExistsError: If note already exists
            ValueError: If name or content is invalid
        """
        if not name or not name.strip():
            raise ValueError("Note name cannot be empty")

        note_path = self._get_note_path(name)

        if note_path.exists():
            raise FileExistsError(f"Note '{name}' already exists")

        timestamp = datetime.now().isoformat()
        full_content = f"# {name}\n\n*Created: {timestamp}*\n\n{content}\n"

        note_path.write_text(full_content, encoding="utf-8")

        return {
            "success": True,
            "message": f"Note '{name}' created successfully",
            "path": str(note_path),
            "timestamp": timestamp,
        }

    def edit_note(self, name: str, content: str) -> dict[str, Any]:
        """
        Edit an existing note by replacing its content.

        Args:
            name: Name of the note to edit
            content: New content for the note

        Returns:
            Dictionary with operation result

        Raises:
            FileNotFoundError: If note doesn't exist
            ValueError: If name is invalid
        """
        if not name or not name.strip():
            raise ValueError("Note name cannot be empty")

        note_path = self._get_note_path(name)

        if not note_path.exists():
            raise FileNotFoundError(
                f"Note '{name}' not found. Use create_note to create a new note."
            )

        timestamp = datetime.now().isoformat()
        full_content = f"# {name}\n\n*Last edited: {timestamp}*\n\n{content}\n"

        note_path.write_text(full_content, encoding="utf-8")

        return {
            "success": True,
            "message": f"Note '{name}' updated successfully",
            "path": str(note_path),
            "timestamp": timestamp,
        }


# Initialize the notes manager
notes_manager = NotesManager(NOTES_DIR)


@mcp.tool()
def create_note(name: str, content: str) -> dict[str, Any]:
    """
    Create a new note with the specified name and content.

    The note will be saved as a markdown file with automatic timestamps.
    Returns an error if a note with the same name already exists.

    Args:
        name: Name of the note (will be used as filename)
        content: Content to write to the note

    Returns:
        Dictionary containing success status, message, path, and timestamp
    """
    return notes_manager.create_note(name, content)


@mcp.tool()
def edit_note(name: str, content: str) -> dict[str, Any]:
    """
    Edit an existing note by replacing its content.

    The note must already exist. Updates the timestamp to reflect the edit time.
    Returns an error if the note doesn't exist.

    Args:
        name: Name of the note to edit
        content: New content for the note

    Returns:
        Dictionary containing success status, message, path, and timestamp
    """
    return notes_manager.edit_note(name, content)


if __name__ == "__main__":
    mcp.run()
