"""
Entry point for Slack MCP Server.

This module provides the main entry point for running the server
as a standalone application or as part of a larger system.
"""

import asyncio
import sys
import logging
from slack_mcp_server import SlackMCPServer
from exceptions import ConfigurationError, SlackMCPError

logger = logging.getLogger(__name__)


def main() -> int:
    """
    Main entry point for the application.
    
    Returns:
        Exit code (0 for success, non-zero for failure)
    """
    try:
        # Run the async server
        asyncio.run(run_server())
        return 0
        
    except ConfigurationError as e:
        logger.error(f"Configuration error: {e}")
        print(f"ERROR: {e}", file=sys.stderr)
        print("\nPlease ensure the following environment variables are set:")
        print("  - SLACK_BOT_TOKEN: Your Slack Bot User OAuth Token")
        print("  - SLACK_WORKSPACE_ID: Your Slack Workspace ID (optional)")
        return 1
        
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
        return 0
        
    except SlackMCPError as e:
        logger.error(f"Server error: {e}")
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
        
    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        print(f"FATAL ERROR: {e}", file=sys.stderr)
        return 1


async def run_server() -> None:
    """
    Initialize and run the Slack MCP Server.
    
    Raises:
        ConfigurationError: If configuration is invalid
        SlackMCPError: If server fails to start
    """
    logger.info("Initializing Slack MCP Server")
    
    server = SlackMCPServer()
    
    logger.info("Server initialized successfully")
    logger.info("Starting server...")
    
    await server.run()


if __name__ == "__main__":
    sys.exit(main())
