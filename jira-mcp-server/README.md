# Jira MCP Server

A Model Context Protocol (MCP) server that provides tools for interacting with Jira. This server enables you to create epics, user stories, and tasks in your Jira projects.

## Features

- **Create Epics**: Create new epics with name and description
- **Create User Stories**: Create user stories and optionally link them to epics
- **Create Tasks**: Create tasks and optionally assign them or link to parent issues
- **List Projects**: View all accessible Jira projects
- **Search Issues**: Search for issues using JQL (Jira Query Language)

## Prerequisites

- Python 3.10 or higher
- A Jira account with API access
- Jira API token

---

## Step-by-Step Setup Guide

### Step 1: Get Your Jira Credentials

#### 1.1 Find Your Jira URL
Your Jira URL is typically in one of these formats:
- Cloud: `https://your-domain.atlassian.net`
- Self-hosted: `https://jira.your-company.com`

#### 1.2 Get Your Jira Email
This is the email address you use to log into Jira.

#### 1.3 Generate an API Token

**For Jira Cloud:**
1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
2. Click "Create API token"
3. Give it a name (e.g., "MCP Server")
4. Click "Create"
5. **Copy the token immediately** (you won't be able to see it again!)

**For Jira Server/Data Center:**
1. You may need to use a Personal Access Token (PAT)
2. Go to your Jira profile settings
3. Look for "Personal Access Tokens"
4. Create a new token with appropriate permissions

### Step 2: Install Dependencies

```bash
cd jira-mcp-server

# Install Python dependencies
pip install -r requirements.txt
```

Or if using uv (recommended):
```bash
cd jira-mcp-server
uv pip install -r requirements.txt
```

### Step 3: Configure Environment Variables

Create a `.env` file in the `jira-mcp-server` directory:

```bash
cp .env.example .env
```

Then edit `.env` with your credentials:

```
JIRA_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your_api_token_here
```

**IMPORTANT**: Never commit your `.env` file to version control!

### Step 4: Test Your Connection

You can test your Jira connection with the example client:

```bash
python client_example.py
```

This will list all your accessible projects.

---

## Using the MCP Server

### Running the Server

The MCP server uses stdio (standard input/output) for communication:

```bash
python jira_mcp_server.py
```

### Available Tools

#### 1. create_epic

Creates a new epic in Jira.

**Parameters:**
- `project_key` (required): Project key (e.g., "PROJ")
- `summary` (required): Epic title
- `epic_name` (required): Short epic name
- `description` (optional): Detailed description

**Example:**
```json
{
  "project_key": "PROJ",
  "summary": "Customer Authentication System",
  "epic_name": "Auth System",
  "description": "Build a comprehensive authentication system with OAuth2 support"
}
```

#### 2. create_story

Creates a new user story in Jira.

**Parameters:**
- `project_key` (required): Project key
- `summary` (required): Story title
- `description` (optional): Detailed description
- `epic_link` (optional): Epic key to link to (e.g., "PROJ-123")
- `story_points` (optional): Story points estimation

**Example:**
```json
{
  "project_key": "PROJ",
  "summary": "As a user, I want to log in with Google OAuth",
  "description": "Implement Google OAuth integration for user authentication",
  "epic_link": "PROJ-1",
  "story_points": 5
}
```

#### 3. create_task

Creates a new task in Jira.

**Parameters:**
- `project_key` (required): Project key
- `summary` (required): Task title
- `description` (optional): Detailed description
- `parent_key` (optional): Parent issue key (story or epic)
- `assignee` (optional): Assignee username
- `priority` (optional): Priority level (Highest, High, Medium, Low, Lowest)

**Example:**
```json
{
  "project_key": "PROJ",
  "summary": "Set up OAuth2 client credentials",
  "description": "Register application with Google Cloud Console and obtain OAuth2 credentials",
  "parent_key": "PROJ-2",
  "priority": "High"
}
```

#### 4. list_projects

Lists all accessible Jira projects.

**Parameters:** None

#### 5. search_issues

Search for issues using JQL (Jira Query Language).

**Parameters:**
- `jql` (required): JQL query string
- `max_results` (optional): Maximum results (default: 50)

**Example:**
```json
{
  "jql": "project = PROJ AND type = Epic AND status = 'In Progress'",
  "max_results": 10
}
```

---

## Creating a Jira Client (Step-by-Step)

Here's how to create a client to interact with your Jira MCP server:

### Option 1: Using MCP Client Library

```python
# client_mcp.py
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    # Configure server connection
    server_params = StdioServerParameters(
        command="python",
        args=["jira_mcp_server.py"],
        env=None  # Will inherit environment variables from .env
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()

            # List available tools
            tools = await session.list_tools()
            print("Available tools:")
            for tool in tools.tools:
                print(f"- {tool.name}: {tool.description}")

            # Create an epic
            result = await session.call_tool(
                "create_epic",
                arguments={
                    "project_key": "PROJ",
                    "summary": "Q1 2026 Feature Development",
                    "epic_name": "Q1 Features",
                    "description": "All features planned for Q1 2026"
                }
            )
            print(f"\nEpic created: {result.content[0].text}")

            # Create a user story
            result = await session.call_tool(
                "create_story",
                arguments={
                    "project_key": "PROJ",
                    "summary": "As a user, I want to export data to CSV",
                    "description": "Users should be able to export their data in CSV format",
                    "story_points": 3
                }
            )
            print(f"\nStory created: {result.content[0].text}")

            # Create a task
            result = await session.call_tool(
                "create_task",
                arguments={
                    "project_key": "PROJ",
                    "summary": "Write CSV export unit tests",
                    "description": "Create comprehensive unit tests for CSV export functionality",
                    "priority": "High"
                }
            )
            print(f"\nTask created: {result.content[0].text}")

if __name__ == "__main__":
    asyncio.run(main())
```

### Option 2: Using Direct Jira Client (Without MCP)

```python
# client_direct_jira.py
from jira import JIRA
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Connect to Jira
jira = JIRA(
    server=os.getenv("JIRA_URL"),
    basic_auth=(os.getenv("JIRA_EMAIL"), os.getenv("JIRA_API_TOKEN"))
)

# List all projects
print("Available Projects:")
projects = jira.projects()
for project in projects:
    print(f"- {project.key}: {project.name}")

# Create an Epic
epic = jira.create_issue(
    project={"key": "PROJ"},
    summary="Q1 2026 Feature Development",
    description="All features planned for Q1 2026",
    issuetype={"name": "Epic"}
)
print(f"\nEpic created: {epic.key}")

# Create a User Story
story = jira.create_issue(
    project={"key": "PROJ"},
    summary="As a user, I want to export data to CSV",
    description="Users should be able to export their data in CSV format",
    issuetype={"name": "Story"}
)
print(f"Story created: {story.key}")

# Create a Task
task = jira.create_issue(
    project={"key": "PROJ"},
    summary="Write CSV export unit tests",
    description="Create comprehensive unit tests for CSV export functionality",
    issuetype={"name": "Task"},
    priority={"name": "High"}
)
print(f"Task created: {task.key}")
```

---

## Understanding the Flow

### How MCP Works

1. **Server**: Your MCP server (`jira_mcp_server.py`) exposes "tools" that can be called
2. **Client**: A client connects to the server via stdio and calls these tools
3. **Communication**: Uses JSON-RPC over standard input/output

```
┌─────────────┐                    ┌──────────────────┐                    ┌─────────────┐
│   Client    │◄──────stdio────────►│   MCP Server    │◄──────REST API────►│    Jira     │
│  (Claude,   │   (JSON-RPC)        │ (jira_mcp_       │   (HTTP)           │  (Cloud/    │
│   Custom)   │                     │   server.py)     │                    │   Server)   │
└─────────────┘                    └──────────────────┘                    └─────────────┘
```

### Client Flow Explained

**Step 1: Establish Connection**
```python
server_params = StdioServerParameters(
    command="python",
    args=["jira_mcp_server.py"]
)
```
- Launches the MCP server as a subprocess
- Communication happens through stdin/stdout

**Step 2: Initialize Session**
```python
async with ClientSession(read, write) as session:
    await session.initialize()
```
- Creates a session for communicating with the server
- Initializes the MCP protocol handshake

**Step 3: Discover Tools**
```python
tools = await session.list_tools()
```
- Queries the server for available tools
- Each tool has a name, description, and input schema

**Step 4: Call Tools**
```python
result = await session.call_tool("create_epic", arguments={...})
```
- Sends a tool call request to the server
- Server processes the request and returns results

---

## Troubleshooting

### Common Issues

**Issue: "Missing required environment variables"**
- Make sure your `.env` file exists and contains all required variables
- Verify the file is in the same directory as your script

**Issue: "Authentication failed"**
- Check that your API token is correct and hasn't expired
- Verify your email matches your Jira account
- Ensure your Jira URL is correct (include `https://`)

**Issue: "Project not found"**
- Verify the project key is correct (case-sensitive!)
- Ensure you have permission to access the project
- Use `list_projects` tool to see available projects

**Issue: "Epic/Story type not found"**
- Your Jira instance may use different issue type names
- Check your Jira project settings for available issue types
- Modify the `issuetype` in the code if needed

**Issue: Custom field errors**
- Epic Name, Epic Link, and Story Points are custom fields
- Field IDs vary by Jira instance
- The server attempts to find them automatically, but may need adjustment

### Finding Custom Field IDs

If you need to find custom field IDs for your Jira instance:

```python
from jira import JIRA
import os
from dotenv import load_dotenv

load_dotenv()
jira = JIRA(
    server=os.getenv("JIRA_URL"),
    basic_auth=(os.getenv("JIRA_EMAIL"), os.getenv("JIRA_API_TOKEN"))
)

# List all fields
for field in jira.fields():
    print(f"{field['name']}: {field['id']}")
```

---

## Quick Start Example

1. **Set up your environment:**
```bash
cd jira-mcp-server
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your credentials
```

2. **List your projects:**
```bash
python client_example.py
```

3. **Create an epic, story, and task:**
```bash
python client_full_example.py
```

---

## Integration with Claude Desktop

To use this MCP server with Claude Desktop, add to your Claude config:

**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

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

After adding this configuration, restart Claude Desktop and you'll be able to ask Claude to create Jira issues for you!

---

## API Reference

### Jira Python Library

The server uses the `jira` Python library. Here are some common operations:

```python
from jira import JIRA

# Connect
jira = JIRA(server="https://your-domain.atlassian.net",
            basic_auth=("email@example.com", "api_token"))

# Create issue
issue = jira.create_issue(
    project={"key": "PROJ"},
    summary="Issue title",
    description="Issue description",
    issuetype={"name": "Task"}
)

# Search issues
issues = jira.search_issues("project = PROJ AND status = 'In Progress'")

# Update issue
issue.update(fields={"summary": "New title"})

# Add comment
jira.add_comment(issue, "This is a comment")

# Transition issue
jira.transition_issue(issue, "Done")
```

### JQL (Jira Query Language) Examples

```
# Find all epics in a project
project = PROJ AND type = Epic

# Find high priority bugs
project = PROJ AND type = Bug AND priority = High

# Find issues assigned to you
assignee = currentUser() AND status != Done

# Find issues created this week
created >= startOfWeek()

# Complex query
project = PROJ AND type IN (Story, Task) AND sprint = "Sprint 1" AND status = "In Progress"
```

---

## Project Structure

```
jira-mcp-server/
├── jira_mcp_server.py      # Main MCP server implementation
├── client_example.py        # Simple example client
├── client_full_example.py   # Complete example with all features
├── requirements.txt         # Python dependencies
├── .env.example            # Example environment variables
├── .env                    # Your credentials (git-ignored)
└── README.md              # This file
```

---

## Security Best Practices

1. **Never commit your `.env` file** - Add it to `.gitignore`
2. **Rotate API tokens regularly** - Generate new tokens periodically
3. **Use minimal permissions** - Only grant necessary permissions to API tokens
4. **Secure storage** - Store credentials securely, consider using a secrets manager
5. **Environment isolation** - Use different tokens for dev/staging/production

---

## Advanced Usage

### Custom Field Handling

Some Jira installations have custom fields. To work with them:

```python
# Find custom field IDs
fields = jira.fields()
for field in fields:
    if 'custom' in field['id']:
        print(f"{field['name']}: {field['id']}")

# Use custom field when creating issue
issue = jira.create_issue(
    project={"key": "PROJ"},
    summary="Issue with custom field",
    issuetype={"name": "Task"},
    customfield_10001="Custom value"  # Replace with your field ID
)
```

### Linking Issues

```python
# Link issues (e.g., "blocks", "relates to")
jira.create_issue_link(
    type="Blocks",
    inwardIssue="PROJ-1",
    outwardIssue="PROJ-2"
)
```

### Attachments

```python
# Add attachment to issue
with open("document.pdf", "rb") as f:
    jira.add_attachment(issue=issue, attachment=f)
```

---

## Contributing

Feel free to extend this MCP server with additional Jira operations like:
- Transitioning issues (moving through workflow states)
- Adding comments
- Managing sprints
- Assigning issues
- Adding labels and components
- Managing attachments

---

## License

MIT License - Feel free to use and modify as needed.

---

## Support

For issues with:
- **MCP Protocol**: Check [MCP documentation](https://modelcontextprotocol.io)
- **Jira API**: Check [Jira REST API docs](https://developer.atlassian.com/cloud/jira/platform/rest/v3/)
- **Python Jira Library**: Check [jira-python docs](https://jira.readthedocs.io/)
