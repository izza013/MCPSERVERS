# FastMCP Jira Server Guide

This guide explains how to use the Jira MCP server built with **FastMCP**, a simplified framework for creating MCP servers.

## Why FastMCP?

FastMCP makes building MCP servers incredibly simple:

**Traditional MCP:**
```python
@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="create_task",
            description="Create a task",
            inputSchema={
                "type": "object",
                "properties": {
                    "summary": {"type": "string", "description": "..."},
                    "project_key": {"type": "string", "description": "..."}
                },
                "required": ["summary", "project_key"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "create_task":
        return create_task(arguments)
```

**FastMCP:**
```python
@mcp.tool()
def create_task(project_key: str, summary: str, description: str = "") -> str:
    """Create a task in Jira

    Args:
        project_key: The project key
        summary: Task title
        description: Task description
    """
    # Your implementation
    return "Task created!"
```

FastMCP automatically:
- Generates JSON schemas from type hints
- Extracts descriptions from docstrings
- Handles tool registration and routing
- Manages async/sync compatibility

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `fastmcp` - The FastMCP framework
- `jira` - Jira Python client
- `python-dotenv` - Environment variable management

### 2. Configure Environment

Create a `.env` file:

```bash
cp .env.example .env
```

Edit `.env`:
```
JIRA_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your_api_token_here
JIRA_PROJECT_KEY=PROJ
```

### 3. Run the Server

**Option A: Run directly**
```bash
python jira_mcp_server.py
```

**Option B: With FastMCP CLI (for debugging)**
```bash
fastmcp dev jira_mcp_server.py
```

### 4. Test the Server

```bash
python test_server.py
```

## How FastMCP Works

### 1. Initialize FastMCP

```python
from fastmcp import FastMCP

mcp = FastMCP("Jira MCP Server")
```

### 2. Define Tools with Decorators

```python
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
    # Implementation here
    return "Epic created!"
```

FastMCP extracts:
- **Function name** → Tool name (`create_epic`)
- **Type hints** → JSON schema types
- **Docstring first line** → Tool description
- **Args section** → Parameter descriptions
- **Default values** → Optional parameters

### 3. Run the Server

```python
if __name__ == "__main__":
    mcp.run()
```

That's it! FastMCP handles all the MCP protocol details.

## Creating Custom Tools

### Basic Tool

```python
@mcp.tool()
def get_issue(issue_key: str) -> str:
    """Get details of a Jira issue"""
    jira = get_jira_client()
    issue = jira.issue(issue_key)
    return f"{issue.key}: {issue.fields.summary}"
```

### Tool with Optional Parameters

```python
@mcp.tool()
def transition_issue(
    issue_key: str,
    transition_name: str,
    comment: str = ""
) -> str:
    """Transition a Jira issue to a new status

    Args:
        issue_key: The issue key (e.g., 'PROJ-123')
        transition_name: Name of the transition (e.g., 'Done')
        comment: Optional comment to add
    """
    jira = get_jira_client()

    # Find transition ID
    transitions = jira.transitions(issue_key)
    transition_id = None
    for t in transitions:
        if t['name'].lower() == transition_name.lower():
            transition_id = t['id']
            break

    if not transition_id:
        return f"Transition '{transition_name}' not found"

    # Perform transition
    jira.transition_issue(issue_key, transition_id)

    # Add comment if provided
    if comment:
        jira.add_comment(issue_key, comment)

    return f"Issue {issue_key} transitioned to {transition_name}"
```

### Tool with Complex Return Types

```python
from typing import List, Dict

@mcp.tool()
def get_sprint_info(board_id: int) -> str:
    """Get information about active sprints

    Args:
        board_id: The board ID
    """
    jira = get_jira_client()
    sprints = jira.sprints(board_id, state='active')

    if not sprints:
        return "No active sprints found"

    result = "Active Sprints:\n\n"
    for sprint in sprints:
        result += f"- {sprint.name}\n"
        result += f"  Goal: {sprint.goal or 'No goal set'}\n"
        result += f"  State: {sprint.state}\n\n"

    return result
```

## Available Tools

### create_epic
Create a new epic in Jira.

**Parameters:**
- `project_key` (required): Project key like "PROJ"
- `summary` (required): Epic title
- `epic_name` (required): Short epic identifier
- `description` (optional): Detailed description

**Example:**
```python
result = await session.call_tool(
    "create_epic",
    arguments={
        "project_key": "PROJ",
        "summary": "Q2 Features",
        "epic_name": "Q2",
        "description": "All Q2 2026 features"
    }
)
```

### create_story
Create a user story.

**Parameters:**
- `project_key` (required): Project key
- `summary` (required): Story title
- `description` (optional): Story description
- `epic_link` (optional): Epic key to link to
- `story_points` (optional): Story points

### create_task
Create a task.

**Parameters:**
- `project_key` (required): Project key
- `summary` (required): Task title
- `description` (optional): Task description
- `parent_key` (optional): Parent issue key
- `assignee` (optional): Assignee username
- `priority` (optional): Priority level

### list_projects
List all accessible Jira projects.

### search_issues
Search for issues using JQL.

**Parameters:**
- `jql` (required): JQL query string
- `max_results` (optional): Max results (default: 50)

## Using with Claude Desktop

Add to your Claude Desktop config:

**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
**macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "jira": {
      "command": "python",
      "args": ["c:/Users/izza.s/slack_bot/jira-mcp-server/jira_mcp_server.py"],
      "env": {
        "JIRA_URL": "https://your-domain.atlassian.net",
        "JIRA_EMAIL": "your-email@example.com",
        "JIRA_API_TOKEN": "your_api_token_here"
      }
    }
  }
}
```

Restart Claude Desktop, and you can now ask Claude to create Jira issues!

## Debugging with FastMCP

FastMCP includes a dev mode for easier debugging:

```bash
# Install FastMCP CLI
pip install fastmcp[cli]

# Run in dev mode
fastmcp dev jira_mcp_server.py

# Run with auto-reload
fastmcp dev --reload jira_mcp_server.py
```

Dev mode provides:
- Better error messages
- Request/response logging
- Auto-reload on file changes

## Best Practices

### 1. Use Type Hints
```python
# Good
def create_task(project_key: str, summary: str) -> str:
    ...

# Bad - FastMCP can't generate proper schema
def create_task(project_key, summary):
    ...
```

### 2. Write Good Docstrings
```python
@mcp.tool()
def create_task(project_key: str, summary: str) -> str:
    """Create a task in Jira

    Args:
        project_key: The project key (e.g., 'PROJ')
        summary: Task title
    """
    ...
```

The docstring becomes the tool description that Claude sees!

### 3. Handle Errors Gracefully
```python
@mcp.tool()
def get_issue(issue_key: str) -> str:
    """Get issue details"""
    try:
        jira = get_jira_client()
        issue = jira.issue(issue_key)
        return f"{issue.key}: {issue.fields.summary}"
    except Exception as e:
        return f"Error: Could not find issue {issue_key} - {str(e)}"
```

### 4. Keep Tools Focused
Each tool should do ONE thing well:

```python
# Good - focused tools
@mcp.tool()
def create_task(...): ...

@mcp.tool()
def update_task(...): ...

# Bad - tool does too much
@mcp.tool()
def manage_task(action: str, ...): ...
```

## FastMCP vs Traditional MCP

| Feature | FastMCP | Traditional MCP |
|---------|---------|-----------------|
| Setup | 3 lines | 50+ lines |
| Tool definition | Decorator | Manual schema |
| Type safety | Automatic from hints | Manual |
| Documentation | From docstrings | Manual |
| Learning curve | Minimal | Steep |
| Flexibility | High | Very High |

**Use FastMCP when:**
- Building new MCP servers
- You want rapid development
- Tools have straightforward inputs/outputs

**Use Traditional MCP when:**
- You need low-level control
- Complex custom schemas required
- Working with existing MCP code

## Extending the Server

### Add a New Tool

1. Write the function:
```python
@mcp.tool()
def add_comment(issue_key: str, comment: str) -> str:
    """Add a comment to a Jira issue

    Args:
        issue_key: The issue key
        comment: Comment text
    """
    jira = get_jira_client()
    jira.add_comment(issue_key, comment)
    return f"Comment added to {issue_key}"
```

2. Restart the server. Done!

### Add Resources

FastMCP also supports resources (read-only data):

```python
@mcp.resource("jira://projects")
def get_projects_resource() -> str:
    """Get all Jira projects as a resource"""
    jira = get_jira_client()
    projects = jira.projects()
    return "\n".join([f"{p.key}: {p.name}" for p in projects])
```

### Add Prompts

Create reusable prompt templates:

```python
@mcp.prompt()
def bug_report_template(title: str) -> str:
    """Generate a bug report template

    Args:
        title: Bug title
    """
    return f"""
# Bug Report: {title}

## Description
[Describe the bug]

## Steps to Reproduce
1.
2.
3.

## Expected Behavior
[What should happen]

## Actual Behavior
[What actually happens]

## Environment
- Browser:
- OS:
- Version:
"""
```

## Troubleshooting

### "Module 'fastmcp' not found"
```bash
pip install fastmcp
```

### "Could not connect to Jira"
Check your `.env` file:
- JIRA_URL should include `https://`
- API token should be valid
- Email should match your Jira account

### "Tool not showing up in Claude"
1. Restart Claude Desktop
2. Check the logs (Help > Show Logs)
3. Verify the server path in config is correct

### "Type hints not working"
Use Python 3.10+ for best compatibility:
```bash
python --version  # Should be 3.10+
```

## Resources

- **FastMCP Docs**: https://github.com/jlowin/fastmcp
- **Jira API**: https://developer.atlassian.com/cloud/jira/platform/rest/v3/
- **MCP Protocol**: https://modelcontextprotocol.io/

## Next Steps

1. Add more tools (update issues, manage sprints, etc.)
2. Add error handling and validation
3. Create custom fields support for your Jira instance
4. Add authentication options (OAuth2)
5. Deploy to a server for team use

FastMCP makes all of this simple!
