"""
Complete Jira MCP Client Example

This script demonstrates all features of the Jira MCP server:
- Creating epics
- Creating user stories with epic links
- Creating tasks with parent links
- Searching issues with JQL
"""

import asyncio
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


async def main():
    """Complete demonstration of Jira MCP server features"""

    # You need to set this to your actual project key
    PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", "PROJ")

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

    print("=" * 70)
    print("Jira MCP Server - Complete Example")
    print("=" * 70)

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize connection
            await session.initialize()
            print("\n✓ Connected to Jira MCP Server\n")

            # Step 1: List available projects
            print("Step 1: Listing Available Projects")
            print("-" * 70)
            result = await session.call_tool("list_projects", arguments={})
            print(result.content[0].text)

            # Step 2: Create an Epic
            print("\nStep 2: Creating an Epic")
            print("-" * 70)
            result = await session.call_tool(
                "create_epic",
                arguments={
                    "project_key": PROJECT_KEY,
                    "summary": "Q1 2026 Feature Development",
                    "epic_name": "Q1 Features",
                    "description": "All major features planned for Q1 2026 including authentication, reporting, and integrations"
                }
            )
            print(result.content[0].text)

            # Extract epic key from result (you'd parse this in a real app)
            epic_key = None
            result_text = result.content[0].text
            if "Key:" in result_text:
                epic_key = result_text.split("Key:")[1].split("\n")[0].strip()
                print(f"\n✓ Epic Key: {epic_key}")

            # Step 3: Create a User Story
            print("\n\nStep 3: Creating a User Story")
            print("-" * 70)

            story_args = {
                "project_key": PROJECT_KEY,
                "summary": "As a user, I want to export my data to CSV format",
                "description": "Users should be able to export their data in CSV format for offline analysis and reporting purposes",
                "story_points": 5
            }

            # Link to epic if we have one
            if epic_key:
                story_args["epic_link"] = epic_key

            result = await session.call_tool("create_story", arguments=story_args)
            print(result.content[0].text)

            # Extract story key
            story_key = None
            result_text = result.content[0].text
            if "Key:" in result_text:
                story_key = result_text.split("Key:")[1].split("\n")[0].strip()
                print(f"\n✓ Story Key: {story_key}")

            # Step 4: Create Tasks
            print("\n\nStep 4: Creating Tasks")
            print("-" * 70)

            tasks = [
                {
                    "summary": "Design CSV export data structure",
                    "description": "Define the data structure and fields to be included in CSV export",
                    "priority": "High"
                },
                {
                    "summary": "Implement CSV export backend API",
                    "description": "Create REST API endpoint for CSV export functionality",
                    "priority": "High"
                },
                {
                    "summary": "Create CSV export UI button",
                    "description": "Add export button to user dashboard with proper styling",
                    "priority": "Medium"
                }
            ]

            created_tasks = []
            for i, task_data in enumerate(tasks, 1):
                task_args = {
                    "project_key": PROJECT_KEY,
                    "summary": task_data["summary"],
                    "description": task_data["description"],
                    "priority": task_data["priority"]
                }

                # Link to story if we have one
                if story_key:
                    task_args["parent_key"] = story_key

                result = await session.call_tool("create_task", arguments=task_args)
                print(f"\nTask {i}:")
                print(result.content[0].text)

                result_text = result.content[0].text
                if "Key:" in result_text:
                    task_key = result_text.split("Key:")[1].split("\n")[0].strip()
                    created_tasks.append(task_key)

            # Step 5: Search for created issues
            print("\n\nStep 5: Searching for Created Issues")
            print("-" * 70)

            jql = f"project = {PROJECT_KEY} ORDER BY created DESC"
            result = await session.call_tool(
                "search_issues",
                arguments={
                    "jql": jql,
                    "max_results": 10
                }
            )
            print(result.content[0].text)

            # Summary
            print("\n" + "=" * 70)
            print("Summary")
            print("=" * 70)
            print(f"✓ Created 1 Epic" + (f": {epic_key}" if epic_key else ""))
            print(f"✓ Created 1 User Story" + (f": {story_key}" if story_key else ""))
            print(f"✓ Created {len(created_tasks)} Tasks" + (f": {', '.join(created_tasks)}" if created_tasks else ""))
            print("\nAll issues have been created successfully in Jira!")
            print("=" * 70)


if __name__ == "__main__":
    print("\nStarting Jira MCP Client Example...\n")
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    except Exception as e:
        print(f"\n\nError: {str(e)}")
        print("\nMake sure:")
        print("1. Your .env file exists with correct credentials")
        print("2. The MCP server dependencies are installed")
        print("3. Your Jira URL, email, and API token are correct")
        print("4. Update JIRA_PROJECT_KEY in .env with a valid project key")
