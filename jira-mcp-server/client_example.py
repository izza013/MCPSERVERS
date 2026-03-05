"""
Simple Jira MCP Client Example

This script demonstrates how to connect to the Jira MCP server
and list available projects.
"""

import asyncio
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


async def main():
    """Main function to demonstrate MCP client usage"""

    # Configure the MCP server connection
    server_params = StdioServerParameters(
        command="python",
        args=["jira_mcp_server.py"],
        env={
            "JIRA_URL": os.getenv("JIRA_URL"),
            "JIRA_EMAIL": os.getenv("JIRA_EMAIL"),
            "JIRA_API_TOKEN": os.getenv("JIRA_API_TOKEN")
        }
    )

    print("Connecting to Jira MCP Server...")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()
            print("Connected successfully!\n")

            # List available tools
            tools = await session.list_tools()
            print("Available Tools:")
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")

            print("\n" + "="*60 + "\n")

            # List projects
            print("Fetching Jira projects...\n")
            result = await session.call_tool("list_projects", arguments={})

            # Display results
            print(result.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())
