"""
Simple test script for Jira MCP Server using FastMCP

This script demonstrates how to test your FastMCP server
"""

import asyncio
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


async def test_jira_server():
    """Test the Jira MCP server"""

    # You need to set this to your actual project key
    PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", "PROJ")

    # Configure server
    server_params = StdioServerParameters(
        command="python",
        args=["jira_mcp_server.py"],
        env={
            "JIRA_URL": os.getenv("JIRA_URL"),
            "JIRA_EMAIL": os.getenv("JIRA_EMAIL"),
            "JIRA_API_TOKEN": os.getenv("JIRA_API_TOKEN")
        }
    )

    print("=" * 70)
    print("Testing Jira MCP Server (FastMCP)")
    print("=" * 70)

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize
            await session.initialize()
            print("\n✓ Connected to Jira MCP Server\n")

            # List available tools
            tools = await session.list_tools()
            print("Available Tools:")
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")

            print("\n" + "-" * 70)

            # Test 1: List projects
            print("\nTest 1: Listing Projects")
            result = await session.call_tool("list_projects", arguments={})
            print(result.content[0].text)

            # Test 2: Create an Epic
            print("\n" + "-" * 70)
            print("\nTest 2: Creating an Epic")
            result = await session.call_tool(
                "create_epic",
                arguments={
                    "project_key": PROJECT_KEY,
                    "summary": "Test Epic from FastMCP",
                    "epic_name": "FastMCP Test",
                    "description": "This is a test epic created using FastMCP"
                }
            )
            print(result.content[0].text)

            # Extract epic key
            epic_key = None
            result_text = result.content[0].text
            if "Key:" in result_text:
                epic_key = result_text.split("Key:")[1].split("\n")[0].strip()

            # Test 3: Create a User Story
            print("\n" + "-" * 70)
            print("\nTest 3: Creating a User Story")

            story_args = {
                "project_key": PROJECT_KEY,
                "summary": "Test Story from FastMCP",
                "description": "This is a test user story created using FastMCP",
                "story_points": 3
            }

            if epic_key:
                story_args["epic_link"] = epic_key

            result = await session.call_tool("create_story", arguments=story_args)
            print(result.content[0].text)

            # Test 4: Create a Task
            print("\n" + "-" * 70)
            print("\nTest 4: Creating a Task")
            result = await session.call_tool(
                "create_task",
                arguments={
                    "project_key": PROJECT_KEY,
                    "summary": "Test Task from FastMCP",
                    "description": "This is a test task created using FastMCP",
                    "priority": "Medium"
                }
            )
            print(result.content[0].text)

            # Test 5: Search issues
            print("\n" + "-" * 70)
            print("\nTest 5: Searching for Recent Issues")
            result = await session.call_tool(
                "search_issues",
                arguments={
                    "jql": f"project = {PROJECT_KEY} ORDER BY created DESC",
                    "max_results": 5
                }
            )
            print(result.content[0].text)

            print("\n" + "=" * 70)
            print("All tests completed successfully!")
            print("=" * 70)


if __name__ == "__main__":
    try:
        asyncio.run(test_jira_server())
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n\nError: {str(e)}")
        print("\nMake sure:")
        print("1. Your .env file exists with correct credentials")
        print("2. FastMCP is installed: pip install fastmcp")
        print("3. Update JIRA_PROJECT_KEY in .env with a valid project key")
