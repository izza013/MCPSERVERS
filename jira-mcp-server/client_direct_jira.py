"""
Direct Jira Client Example (Without MCP)

This script demonstrates how to interact with Jira directly using the jira library,
without the MCP protocol layer. This is useful for understanding the underlying API.
"""

import os
from jira import JIRA
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def main():
    """Direct Jira API demonstration"""

    print("=" * 70)
    print("Direct Jira Client Example (Without MCP)")
    print("=" * 70)

    # Step 1: Connect to Jira
    print("\nStep 1: Connecting to Jira...")
    print("-" * 70)

    jira_url = os.getenv("JIRA_URL")
    jira_email = os.getenv("JIRA_EMAIL")
    jira_api_token = os.getenv("JIRA_API_TOKEN")

    if not all([jira_url, jira_email, jira_api_token]):
        print("Error: Missing environment variables!")
        print("Please create a .env file with:")
        print("  - JIRA_URL")
        print("  - JIRA_EMAIL")
        print("  - JIRA_API_TOKEN")
        return

    # Create Jira client
    jira = JIRA(
        server=jira_url,
        basic_auth=(jira_email, jira_api_token)
    )
    print(f"✓ Connected to {jira_url}")

    # Step 2: List all projects
    print("\n\nStep 2: Listing Available Projects")
    print("-" * 70)

    projects = jira.projects()
    for project in projects:
        print(f"  - {project.key}: {project.name}")

    if not projects:
        print("  No projects found or no access to projects")
        return

    # Get first project for examples
    project_key = os.getenv("JIRA_PROJECT_KEY", projects[0].key)
    print(f"\n✓ Using project: {project_key}")

    # Step 3: Create an Epic
    print("\n\nStep 3: Creating an Epic")
    print("-" * 70)

    epic = jira.create_issue(
        project={"key": project_key},
        summary="Q1 2026 Feature Development",
        description="All major features planned for Q1 2026",
        issuetype={"name": "Epic"}
    )
    print(f"✓ Epic created: {epic.key}")
    print(f"  URL: {jira_url}/browse/{epic.key}")

    # Try to set epic name (custom field)
    try:
        # Find epic name field
        epic_name_field_id = None
        for field in jira.fields():
            if 'epic name' in field['name'].lower():
                epic_name_field_id = field['id']
                break

        if epic_name_field_id:
            epic.update(fields={epic_name_field_id: "Q1 Features"})
            print(f"  ✓ Epic name set")
    except Exception as e:
        print(f"  ⚠ Could not set epic name: {str(e)}")

    # Step 4: Create a User Story
    print("\n\nStep 4: Creating a User Story")
    print("-" * 70)

    story = jira.create_issue(
        project={"key": project_key},
        summary="As a user, I want to export my data to CSV",
        description="Users should be able to export their data in CSV format for offline analysis",
        issuetype={"name": "Story"}
    )
    print(f"✓ Story created: {story.key}")
    print(f"  URL: {jira_url}/browse/{story.key}")

    # Try to link to epic
    try:
        epic_link_field_id = None
        for field in jira.fields():
            if 'epic link' in field['name'].lower():
                epic_link_field_id = field['id']
                break

        if epic_link_field_id:
            story.update(fields={epic_link_field_id: epic.key})
            print(f"  ✓ Linked to epic: {epic.key}")
    except Exception as e:
        print(f"  ⚠ Could not link to epic: {str(e)}")

    # Try to set story points
    try:
        story_points_field_id = None
        for field in jira.fields():
            if 'story points' in field['name'].lower():
                story_points_field_id = field['id']
                break

        if story_points_field_id:
            story.update(fields={story_points_field_id: 5})
            print(f"  ✓ Story points set: 5")
    except Exception as e:
        print(f"  ⚠ Could not set story points: {str(e)}")

    # Step 5: Create Tasks
    print("\n\nStep 5: Creating Tasks")
    print("-" * 70)

    tasks_to_create = [
        {
            "summary": "Design CSV export data structure",
            "description": "Define columns and data format for CSV export",
            "priority": "High"
        },
        {
            "summary": "Implement CSV export backend",
            "description": "Create API endpoint for CSV generation",
            "priority": "High"
        },
        {
            "summary": "Add CSV export button to UI",
            "description": "Add export button with loading state",
            "priority": "Medium"
        }
    ]

    created_tasks = []
    for i, task_data in enumerate(tasks_to_create, 1):
        task = jira.create_issue(
            project={"key": project_key},
            summary=task_data["summary"],
            description=task_data["description"],
            issuetype={"name": "Task"},
            priority={"name": task_data["priority"]}
        )
        created_tasks.append(task.key)
        print(f"\n  Task {i}: {task.key}")
        print(f"    Summary: {task_data['summary']}")
        print(f"    Priority: {task_data['priority']}")
        print(f"    URL: {jira_url}/browse/{task.key}")

    # Step 6: Search for created issues
    print("\n\nStep 6: Searching for Recently Created Issues")
    print("-" * 70)

    jql = f"project = {project_key} AND created >= -1h ORDER BY created DESC"
    issues = jira.search_issues(jql, maxResults=10)

    print(f"\nFound {len(issues)} recent issue(s):")
    for issue in issues:
        print(f"  - {issue.key}: {issue.fields.summary}")
        print(f"    Type: {issue.fields.issuetype.name}")
        print(f"    Status: {issue.fields.status.name}")

    # Step 7: Get issue details
    print("\n\nStep 7: Getting Epic Details")
    print("-" * 70)

    epic_details = jira.issue(epic.key)
    print(f"\nEpic: {epic_details.key}")
    print(f"Summary: {epic_details.fields.summary}")
    print(f"Status: {epic_details.fields.status.name}")
    print(f"Created: {epic_details.fields.created}")
    print(f"Reporter: {epic_details.fields.reporter.displayName}")

    # Summary
    print("\n\n" + "=" * 70)
    print("Execution Summary")
    print("=" * 70)
    print(f"✓ Created 1 Epic: {epic.key}")
    print(f"✓ Created 1 Story: {story.key}")
    print(f"✓ Created {len(created_tasks)} Tasks: {', '.join(created_tasks)}")
    print("\nAll issues have been created successfully!")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n\nError: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Check your .env file has correct credentials")
        print("2. Verify your Jira URL is correct (include https://)")
        print("3. Ensure your API token is valid and not expired")
        print("4. Verify you have permission to create issues in the project")
