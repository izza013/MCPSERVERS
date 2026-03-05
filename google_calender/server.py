"""
Google Calendar MCP Server

A Model Context Protocol server for managing Google Calendar events.
Provides tools for creating, editing, and deleting calendar events using fastmcp.
"""

import os
import pickle
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from fastmcp import FastMCP
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.discovery import Resource


# Configuration
SCOPES = ['https://www.googleapis.com/auth/calendar']
TIMEZONE = 'America/Los_Angeles'  # Pacific Time (PST/PDT)

# Get the directory where this script is located
SCRIPT_DIR = Path(__file__).parent.resolve()
TOKEN_FILE = SCRIPT_DIR / 'token.pickle'
CREDENTIALS_FILE = SCRIPT_DIR / 'credentials.json'


# Initialize FastMCP server
mcp = FastMCP("google-calendar")



def get_calendar_service() -> Resource:
    """
    Authenticate and return Google Calendar service.

    Returns:
        Google Calendar API service resource

    Raises:
        FileNotFoundError: If credentials.json is not found
    """
    creds: Optional[Credentials] = None

    # Load existing credentials
    if TOKEN_FILE.exists():
        with open(TOKEN_FILE, 'rb') as token:
            creds = pickle.load(token)

    # Refresh or create new credentials
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_FILE.exists():
                raise FileNotFoundError(
                    f"'{CREDENTIALS_FILE}' not found. Please download it from Google Cloud Console."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)

        # Save credentials for future use
        with open(TOKEN_FILE, 'wb') as token:
            pickle.dump(creds, token)

    return build('calendar', 'v3', credentials=creds)

@mcp.tool()
def add_event(
    summary: str,
    start_time: str,
    end_time: str,
    description: str = "",
    location: str = ""
) -> dict[str, Any]:
    """
    Add a new event to Google Calendar.

    Creates a calendar event with the specified details and returns the event information.
    Times are interpreted in Pacific Time (PST/PDT).

    Args:
        summary: Event title/name
        start_time: Start time in ISO format (e.g., '2026-03-15T10:00:00') - Pacific Time
        end_time: End time in ISO format (e.g., '2026-03-15T11:00:00') - Pacific Time
        description: Event description (optional)
        location: Event location (optional)

    Returns:
        Dictionary containing success status, event link, and event ID

    Raises:
        FileNotFoundError: If credentials.json is missing
        ValueError: If date format is invalid
    """
    service = get_calendar_service()

    event = {
        'summary': summary,
        'location': location,
        'description': description,
        'start': {
            'dateTime': start_time,
            'timeZone': TIMEZONE,
        },
        'end': {
            'dateTime': end_time,
            'timeZone': TIMEZONE,
        },
    }

    created_event = service.events().insert(calendarId='primary', body=event).execute()

    return {
        "success": True,
        "message": "Event created successfully",
        "event_id": created_event['id'],
        "event_link": created_event.get('htmlLink'),
        "summary": created_event.get('summary')
    }

@mcp.tool()
def edit_event(
    event_id: str,
    summary: Optional[str] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    description: Optional[str] = None,
    location: Optional[str] = None
) -> dict[str, Any]:
    """
    Edit an existing Google Calendar event.

    Updates the specified fields of an existing calendar event.
    Only provided fields will be updated. Times are interpreted in Pacific Time (PST/PDT).

    Args:
        event_id: The ID of the event to edit
        summary: New event title (optional)
        start_time: New start time in ISO format (optional) - Pacific Time
        end_time: New end time in ISO format (optional) - Pacific Time
        description: New event description (optional)
        location: New event location (optional)

    Returns:
        Dictionary containing success status and updated event information

    Raises:
        FileNotFoundError: If credentials.json is missing
        googleapiclient.errors.HttpError: If event is not found
    """
    service = get_calendar_service()

    # Fetch the existing event
    event = service.events().get(calendarId='primary', eventId=event_id).execute()

    # Update only provided fields
    if summary is not None:
        event['summary'] = summary
    if location is not None:
        event['location'] = location
    if description is not None:
        event['description'] = description
    if start_time is not None:
        event['start']['dateTime'] = start_time
        event['start']['timeZone'] = TIMEZONE
    if end_time is not None:
        event['end']['dateTime'] = end_time
        event['end']['timeZone'] = TIMEZONE

    # Save the updated event
    updated_event = service.events().update(
        calendarId='primary',
        eventId=event_id,
        body=event
    ).execute()

    return {
        "success": True,
        "message": "Event updated successfully",
        "event_id": updated_event['id'],
        "event_link": updated_event.get('htmlLink'),
        "summary": updated_event.get('summary')
    }

@mcp.tool()
def list_events(
    start_date: str,
    end_date: str,
    max_results: int = 50
) -> dict[str, Any]:
    """
    List calendar events within a date range.

    Retrieves all events between the specified start and end dates.
    Times are interpreted in Pacific Time (PST/PDT).

    Args:
        start_date: Start date/time in ISO format (e.g., '2026-03-15T00:00:00') - Pacific Time
        end_date: End date/time in ISO format (e.g., '2026-03-20T23:59:59') - Pacific Time
        max_results: Maximum number of events to return (default: 50, max: 250)

    Returns:
        Dictionary containing success status, event count, and list of events

    Raises:
        FileNotFoundError: If credentials.json is missing
        ValueError: If date format is invalid
    """
    service = get_calendar_service()

    # Limit max_results to prevent excessive API calls
    max_results = min(max_results, 250)

    # Query events
    events_result = service.events().list(
        calendarId='primary',
        timeMin=start_date,
        timeMax=end_date,
        maxResults=max_results,
        singleEvents=True,
        orderBy='startTime',
        timeZone=TIMEZONE
    ).execute()

    events = events_result.get('items', [])

    # Format event data
    formatted_events = []
    for event in events:
        start = event['start'].get('dateTime', event['start'].get('date'))
        end = event['end'].get('dateTime', event['end'].get('date'))

        formatted_events.append({
            'id': event['id'],
            'summary': event.get('summary', 'No Title'),
            'start': start,
            'end': end,
            'description': event.get('description', ''),
            'location': event.get('location', ''),
            'link': event.get('htmlLink', '')
        })

    return {
        "success": True,
        "message": f"Found {len(formatted_events)} events",
        "event_count": len(formatted_events),
        "events": formatted_events
    }


@mcp.tool()
def get_today_events() -> dict[str, Any]:
    """
    Get all events scheduled for today.

    Retrieves all events from midnight to midnight today in Pacific Time.
    This is a convenience function for quickly checking today's schedule.

    Returns:
        Dictionary containing success status, event count, and list of today's events

    Raises:
        FileNotFoundError: If credentials.json is missing
    """
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo

    # Get today's date range in Pacific Time
    tz = ZoneInfo(TIMEZONE)
    now = datetime.now(tz)
    start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_day = start_of_day + timedelta(days=1) - timedelta(seconds=1)

    # Format as ISO strings
    start_date = start_of_day.isoformat()
    end_date = end_of_day.isoformat()

    # Use list_events to get today's events
    service = get_calendar_service()

    events_result = service.events().list(
        calendarId='primary',
        timeMin=start_date,
        timeMax=end_date,
        singleEvents=True,
        orderBy='startTime',
        timeZone=TIMEZONE
    ).execute()

    events = events_result.get('items', [])

    # Format event data
    formatted_events = []
    for event in events:
        start = event['start'].get('dateTime', event['start'].get('date'))
        end = event['end'].get('dateTime', event['end'].get('date'))

        formatted_events.append({
            'id': event['id'],
            'summary': event.get('summary', 'No Title'),
            'start': start,
            'end': end,
            'description': event.get('description', ''),
            'location': event.get('location', ''),
            'link': event.get('htmlLink', '')
        })

    return {
        "success": True,
        "message": f"Found {len(formatted_events)} events for today",
        "date": now.strftime('%Y-%m-%d'),
        "event_count": len(formatted_events),
        "events": formatted_events
    }


@mcp.tool()
def search_events(
    query: str,
    max_results: int = 20
) -> dict[str, Any]:
    """
    Search for events by keyword in title or description.

    Searches through calendar events to find those matching the query text.
    Useful for finding specific meetings, topics, or people.

    Args:
        query: Search keyword or phrase (searches in title and description)
        max_results: Maximum number of events to return (default: 20, max: 100)

    Returns:
        Dictionary containing success status, match count, and list of matching events

    Raises:
        FileNotFoundError: If credentials.json is missing
        ValueError: If query is empty
    """
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")

    service = get_calendar_service()

    # Limit max_results to prevent excessive API calls
    max_results = min(max_results, 100)

    # Search events
    events_result = service.events().list(
        calendarId='primary',
        q=query,
        maxResults=max_results,
        singleEvents=True,
        orderBy='startTime',
        timeZone=TIMEZONE
    ).execute()

    events = events_result.get('items', [])

    # Format event data
    formatted_events = []
    for event in events:
        start = event['start'].get('dateTime', event['start'].get('date'))
        end = event['end'].get('dateTime', event['end'].get('date'))

        formatted_events.append({
            'id': event['id'],
            'summary': event.get('summary', 'No Title'),
            'start': start,
            'end': end,
            'description': event.get('description', ''),
            'location': event.get('location', ''),
            'link': event.get('htmlLink', '')
        })

    return {
        "success": True,
        "message": f"Found {len(formatted_events)} events matching '{query}'",
        "query": query,
        "event_count": len(formatted_events),
        "events": formatted_events
    }


@mcp.tool()
def delete_event(event_id: str) -> dict[str, Any]:
    """
    Delete a Google Calendar event.

    Permanently removes an event from the primary calendar.

    Args:
        event_id: The ID of the event to delete

    Returns:
        Dictionary containing success status and confirmation message

    Raises:
        FileNotFoundError: If credentials.json is missing
        googleapiclient.errors.HttpError: If event is not found
    """
    service = get_calendar_service()

    service.events().delete(calendarId='primary', eventId=event_id).execute()

    return {
        "success": True,
        "message": f"Event '{event_id}' deleted successfully",
        "event_id": event_id
    }


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
