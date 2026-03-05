"""
Jira MCP Server - A Model Context Protocol server for Jira integration

This server provides tools to interact with Jira:
- Create epics
- Create user stories
- Create tasks
"""

import os
import logging
from typing import Optional
from jira import JIRA
from fastmcp import FastMCP
from dotenv import load_dotenv

# Load environment variables
dotenv_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = FastMCP("Jira MCP Server")

# Global Jira client instance
jira_client: Optional[JIRA] = None


def get_jira_client() -> JIRA:
    """Get or create Jira client instance"""
    global jira_client

    if jira_client is None:
        jira_url = os.getenv("JIRA_URL")
        jira_email = os.getenv("JIRA_EMAIL")
        jira_api_token = os.getenv("JIRA_API_TOKEN")

        if not all([jira_url, jira_email, jira_api_token]):
            raise ValueError(
                "Missing required environment variables: JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN"
            )

        logger.info(f"Connecting to Jira at {jira_url}")
        jira_client = JIRA(
            server=jira_url,
            basic_auth=(jira_email, jira_api_token)
        )

    return jira_client


@mcp.tool()
def create_epic(
    project_key: str,
    summary: str,
    epic_name: str,
    description: str = ""
) -> str:
    """Create a new epic in Jira

    Args:
        project_key: The project key (e.g., 'PROJ')
        summary: The epic title/summary
        epic_name: The epic name (short identifier)
        description: Detailed description of the epic
    """
    jira = get_jira_client()

    issue_dict = {
        "project": {"key": project_key},
        "summary": summary,
        "description": description,
        "issuetype": {"name": "Epic"},
    }

    # Create the epic
    new_epic = jira.create_issue(fields=issue_dict)

    # Set the epic name using the custom field
    try:
        epic_name_field = jira.fields()
        epic_name_field_id = None
        for field in epic_name_field:
            if 'epic name' in field['name'].lower():
                epic_name_field_id = field['id']
                break

        if epic_name_field_id:
            new_epic.update(fields={epic_name_field_id: epic_name})
    except Exception as e:
        logger.warning(f"Could not set epic name: {str(e)}")

    return f"Epic created successfully!\nKey: {new_epic.key}\nURL: {jira.server_url}/browse/{new_epic.key}"


@mcp.tool()
def create_story(
    project_key: str,
    summary: str,
    description: str = "",
    epic_link: Optional[str] = None,
    story_points: Optional[int] = None
) -> str:
    """Create a new user story in Jira

    Args:
        project_key: The project key (e.g., 'PROJ')
        summary: The story title/summary
        description: Detailed description of the user story
        epic_link: Optional epic key to link this story to (e.g., 'PROJ-123')
        story_points: Optional story points estimation
    """
    jira = get_jira_client()

    issue_dict = {
        "project": {"key": project_key},
        "summary": summary,
        "description": description,
        "issuetype": {"name": "Story"},
    }

    new_story = jira.create_issue(fields=issue_dict)

    # Link to epic if provided
    if epic_link:
        try:
            epic_link_field = None
            for field in jira.fields():
                if 'epic link' in field['name'].lower():
                    epic_link_field = field['id']
                    break

            if epic_link_field:
                new_story.update(fields={epic_link_field: epic_link})
        except Exception as e:
            logger.warning(f"Could not link to epic: {str(e)}")

    # Set story points if provided
    if story_points:
        try:
            story_points_field = None
            for field in jira.fields():
                if 'story points' in field['name'].lower():
                    story_points_field = field['id']
                    break

            if story_points_field:
                new_story.update(fields={story_points_field: story_points})
        except Exception as e:
            logger.warning(f"Could not set story points: {str(e)}")

    return f"User Story created successfully!\nKey: {new_story.key}\nURL: {jira.server_url}/browse/{new_story.key}"


@mcp.tool()
def create_task(
    project_key: str,
    summary: str,
    description: str = "",
    parent_key: Optional[str] = None,
    assignee: Optional[str] = None,
    priority: Optional[str] = None
) -> str:
    """Create a new task in Jira

    Args:
        project_key: The project key (e.g., 'PROJ')
        summary: The task title/summary
        description: Detailed description of the task
        parent_key: Optional parent issue key (story or epic) to link to
        assignee: Optional assignee username or account ID
        priority: Optional priority (Highest, High, Medium, Low, Lowest)
    """
    jira = get_jira_client()

    issue_dict = {
        "project": {"key": project_key},
        "summary": summary,
        "description": description,
        "issuetype": {"name": "Task"},
    }

    # Set priority if provided
    if priority:
        issue_dict["priority"] = {"name": priority}

    # Set assignee if provided
    if assignee:
        issue_dict["assignee"] = {"name": assignee}

    # Set parent if provided (for subtasks)
    if parent_key:
        issue_dict["parent"] = {"key": parent_key}

    new_task = jira.create_issue(fields=issue_dict)

    return f"Task created successfully!\nKey: {new_task.key}\nURL: {jira.server_url}/browse/{new_task.key}"


@mcp.tool()
def list_projects() -> str:
    """List all accessible Jira projects"""
    jira = get_jira_client()
    projects = jira.projects()

    if not projects:
        return "No projects found or no access to projects"

    result = "Available Jira Projects:\n\n"
    for project in projects:
        result += f"- {project.key}: {project.name}\n"

    return result


@mcp.tool()
def search_issues(jql: str, max_results: int = 50) -> str:
    """Search for Jira issues using JQL (Jira Query Language)

    Args:
        jql: JQL query string (e.g., 'project = PROJ AND type = Epic')
        max_results: Maximum number of results to return (default: 50)
    """
    jira = get_jira_client()
    issues = jira.search_issues(jql, maxResults=max_results)

    if not issues:
        return f"No issues found matching query: {jql}"

    result = f"Found {len(issues)} issue(s):\n\n"
    for issue in issues:
        result += f"- {issue.key}: {issue.fields.summary} ({issue.fields.issuetype.name})\n"
        result += f"  Status: {issue.fields.status.name}\n"
        result += f"  URL: {jira.server_url}/browse/{issue.key}\n\n"

    return result


if __name__ == "__main__":
    mcp.run()
