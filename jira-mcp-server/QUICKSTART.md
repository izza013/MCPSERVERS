# Quick Start Guide - Jira MCP Server

This guide will help you get started with the Jira MCP server in just a few minutes.

## What You'll Learn

1. How to set up Jira API credentials
2. How to run the MCP server
3. How to create a client to interact with Jira
4. The difference between MCP and direct Jira API usage

---

## 5-Minute Setup

### 1. Get Your Jira API Token (2 minutes)

**Step 1:** Go to https://id.atlassian.com/manage-profile/security/api-tokens

**Step 2:** Click "Create API token"

**Step 3:** Name it "MCP Server" and click "Create"

**Step 4:** Copy the token (you won't see it again!)

### 2. Configure Your Environment (1 minute)

**Step 1:** Copy the example environment file:
```bash
cd jira-mcp-server
cp .env.example .env
```

**Step 2:** Edit `.env` with your details:
```
JIRA_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=paste_your_token_here
JIRA_PROJECT_KEY=PROJ
```

Replace:
- `your-domain` with your Jira subdomain
- `your-email@example.com` with your Jira email
- `paste_your_token_here` with the API token you just created
- `PROJ` with a valid project key from your Jira

### 3. Install Dependencies (1 minute)

```bash
pip install -r requirements.txt
```

Or with uv:
```bash
uv pip install -r requirements.txt
```

### 4. Test It Out (1 minute)

**Option A: Test with direct Jira client (simpler)**
```bash
python client_direct_jira.py
```

**Option B: Test with MCP client (shows MCP protocol)**
```bash
python client_full_example.py
```

---

## Understanding the Two Approaches

### Approach 1: Direct Jira Client (Traditional)

```python
from jira import JIRA

# Direct connection
jira = JIRA(server="https://...", basic_auth=("email", "token"))

# Create issue directly
issue = jira.create_issue(
    project={"key": "PROJ"},
    summary="My Task",
    issuetype={"name": "Task"}
)
```

**Pros:**
- Simple and direct
- No extra protocol layer
- Easy to understand

**Cons:**
- No standardized interface
- Client needs to know Jira-specific API details
- Hard to swap out with different tools

### Approach 2: MCP Server (Modern)

```python
# Server exposes tools
@app.list_tools()
async def list_tools():
    return [Tool(name="create_task", ...)]

# Client calls tools
result = await session.call_tool("create_task", arguments={...})
```

**Pros:**
- Standardized protocol (MCP)
- Works with Claude and other AI assistants
- Tools are self-describing (include schemas)
- Easy to add more integrations
- Can be used by multiple clients

**Cons:**
- More complex setup
- Additional protocol layer
- Requires async programming

---

## Step-by-Step: Creating Your First Client

### Step 1: Import Required Libraries

```python
import asyncio
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv

load_dotenv()
```

### Step 2: Configure Server Parameters

```python
server_params = StdioServerParameters(
    command="python",                    # Command to run the server
    args=["jira_mcp_server.py"],        # Server script
    env={                                # Environment variables
        "JIRA_URL": os.getenv("JIRA_URL"),
        "JIRA_EMAIL": os.getenv("JIRA_EMAIL"),
        "JIRA_API_TOKEN": os.getenv("JIRA_API_TOKEN")
    }
)
```

This tells the MCP client:
- How to launch the server (python command)
- What script to run (jira_mcp_server.py)
- What credentials to use (from .env)

### Step 3: Connect to the Server

```python
async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
```

This:
- Starts the server as a subprocess
- Establishes stdio communication channels
- Initializes the MCP protocol handshake

### Step 4: Discover Available Tools

```python
tools = await session.list_tools()
for tool in tools.tools:
    print(f"{tool.name}: {tool.description}")
```

This asks the server: "What can you do?"

### Step 5: Call Tools

```python
result = await session.call_tool(
    "create_epic",
    arguments={
        "project_key": "PROJ",
        "summary": "My Epic",
        "epic_name": "Epic Name",
        "description": "Epic description"
    }
)

print(result.content[0].text)
```

This sends a tool call request and gets back the result.

### Complete Example

```python
async def main():
    server_params = StdioServerParameters(
        command="python",
        args=["jira_mcp_server.py"],
        env={
            "JIRA_URL": os.getenv("JIRA_URL"),
            "JIRA_EMAIL": os.getenv("JIRA_EMAIL"),
            "JIRA_API_TOKEN": os.getenv("JIRA_API_TOKEN")
        }
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize
            await session.initialize()

            # Create an epic
            result = await session.call_tool(
                "create_epic",
                arguments={
                    "project_key": "PROJ",
                    "summary": "My First Epic",
                    "epic_name": "First Epic"
                }
            )
            print(result.content[0].text)

asyncio.run(main())
```

---

## Common Jira Operations

### Creating Different Issue Types

```python
# Epic
epic = jira.create_issue(
    project={"key": "PROJ"},
    summary="Epic Title",
    issuetype={"name": "Epic"}
)

# Story
story = jira.create_issue(
    project={"key": "PROJ"},
    summary="Story Title",
    issuetype={"name": "Story"}
)

# Task
task = jira.create_issue(
    project={"key": "PROJ"},
    summary="Task Title",
    issuetype={"name": "Task"}
)

# Bug
bug = jira.create_issue(
    project={"key": "PROJ"},
    summary="Bug Title",
    issuetype={"name": "Bug"}
)

# Subtask (requires parent)
subtask = jira.create_issue(
    project={"key": "PROJ"},
    summary="Subtask Title",
    issuetype={"name": "Sub-task"},
    parent={"key": "PROJ-123"}
)
```

### Useful JQL Queries

```python
# All open issues in project
jira.search_issues("project = PROJ AND status != Done")

# Your assigned issues
jira.search_issues("assignee = currentUser() AND status = 'In Progress'")

# All epics
jira.search_issues("project = PROJ AND type = Epic")

# Issues created today
jira.search_issues("project = PROJ AND created >= startOfDay()")

# High priority bugs
jira.search_issues("project = PROJ AND type = Bug AND priority = High")
```

### Updating Issues

```python
# Get issue
issue = jira.issue("PROJ-123")

# Update fields
issue.update(
    summary="New title",
    description="New description"
)

# Add comment
jira.add_comment(issue, "This is a comment")

# Change assignee
issue.update(assignee={"name": "username"})

# Transition (change status)
# First, find available transitions
transitions = jira.transitions(issue)
for t in transitions:
    print(f"{t['id']}: {t['name']}")

# Then transition
jira.transition_issue(issue, "31")  # Use transition ID
```

---

## Next Steps

1. **Customize the server**: Add more tools like updating issues, adding comments, etc.
2. **Error handling**: Add better error messages and validation
3. **Authentication**: Consider adding support for OAuth2
4. **Custom fields**: Map your Jira custom fields in the server
5. **Workflows**: Add tools to transition issues through your workflow

---

## Helpful Resources

- **Jira REST API**: https://developer.atlassian.com/cloud/jira/platform/rest/v3/
- **Jira Python Library**: https://jira.readthedocs.io/
- **MCP Documentation**: https://modelcontextprotocol.io/
- **JQL Reference**: https://support.atlassian.com/jira-service-management-cloud/docs/use-advanced-search-with-jira-query-language-jql/

---

## Troubleshooting

### "Authentication failed"
- Verify API token is correct
- Check email matches your Jira account
- Ensure URL includes `https://`

### "Project not found"
- Run `client_direct_jira.py` to see available projects
- Check project key is uppercase
- Verify you have project access

### "Epic/Story not available"
- Some Jira projects don't have Epic or Story types
- Check project settings for available issue types
- You may need different license (e.g., Jira Software vs Jira Work Management)

### Custom field errors
- Custom field IDs vary by Jira instance
- Use the field discovery script in README.md
- Update the server code with correct field IDs
