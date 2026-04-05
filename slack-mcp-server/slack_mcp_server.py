"""
Slack MCP Server - Main Implementation
Provides MCP protocol integration for Slack workspace operations.

This module implements the core MCP server following the Model Context Protocol
specification, enabling AI assistants to interact with Slack workspaces through
standardized tool interfaces.
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime

from mcp.server import Server
from mcp.types import Tool, TextContent
from mcp.server.stdio import stdio_server

from config import Config
from exceptions import (
    SlackMCPError,
    ConfigurationError,
    ProtocolError,
    RateLimitError
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SlackMCPServer:
    """
    Slack MCP Server implementation.
    
    This class handles MCP protocol communication and tool registration
    for Slack workspace operations. It follows the existing pattern from
    jira-mcp-server for consistency.
    
    Attributes:
        config: Configuration instance containing server settings
        server: MCP Server instance
        tools: Dictionary of registered tools
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize the Slack MCP Server.
        
        Args:
            config: Optional configuration instance. If not provided,
                   loads from environment variables.
        
        Raises:
            ConfigurationError: If required configuration is missing
        """
        self.config = config or Config()
        self.server = Server("slack-mcp-server")
        self.tools: Dict[str, Tool] = {}
        
        logger.info("Initializing Slack MCP Server")
        self._validate_configuration()
        self._register_tools()
        
    def _validate_configuration(self) -> None:
        """
        Validate server configuration.
        
        Raises:
            ConfigurationError: If configuration is invalid
        """
        try:
            if not self.config.validate():
                raise ConfigurationError(
                    "Invalid configuration: Missing required settings"
                )
            logger.info("Configuration validated successfully")
        except Exception as e:
            logger.error(f"Configuration validation failed: {e}")
            raise ConfigurationError(f"Configuration error: {e}")
    
    def _register_tools(self) -> None:
        """
        Register all available MCP tools.
        
        This method sets up the tool registry following MCP protocol
        specifications. Tools will be implemented in subsequent tickets.
        """
        logger.info("Registering MCP tools")
        
        # Tool registration will be expanded in subsequent tickets
        # SINDH-16: Channel Management Tools
        # SINDH-22: Message Operations
        # SINDH-15: Authentication & Authorization
        
        # Placeholder for future tool registration
        self.tools = {
            "health_check": Tool(
                name="health_check",
                description="Check server health and connectivity",
                inputSchema={
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            )
        }
        
        logger.info(f"Registered {len(self.tools)} tools")
    
    async def handle_tool_call(
        self,
        tool_name: str,
        arguments: Dict[str, Any]
    ) -> List[TextContent]:
        """
        Handle incoming tool call requests.
        
        This method processes tool invocations following MCP protocol,
        validates inputs, executes the requested operation, and formats
        the response.
        
        Args:
            tool_name: Name of the tool to invoke
            arguments: Dictionary of tool arguments
            
        Returns:
            List of TextContent responses
            
        Raises:
            ProtocolError: If tool invocation fails
            RateLimitError: If rate limit is exceeded
        """
        logger.info(f"Handling tool call: {tool_name}")
        
        try:
            # Validate tool exists
            if tool_name not in self.tools:
                raise ProtocolError(f"Unknown tool: {tool_name}")
            
            # Validate arguments against tool schema
            self._validate_arguments(tool_name, arguments)
            
            # Execute tool (implementation in subsequent tickets)
            result = await self._execute_tool(tool_name, arguments)
            
            # Format response
            return [TextContent(
                type="text",
                text=str(result)
            )]
            
        except RateLimitError as e:
            logger.warning(f"Rate limit exceeded: {e}")
            raise
        except Exception as e:
            logger.error(f"Tool execution failed: {e}")
            raise ProtocolError(f"Tool execution error: {e}")
    
    def _validate_arguments(
        self,
        tool_name: str,
        arguments: Dict[str, Any]
    ) -> None:
        """
        Validate tool arguments against schema.
        
        Args:
            tool_name: Name of the tool
            arguments: Arguments to validate
            
        Raises:
            ProtocolError: If validation fails
        """
        tool = self.tools[tool_name]
        schema = tool.inputSchema
        required = schema.get("required", [])
        
        # Check required fields
        for field in required:
            if field not in arguments:
                raise ProtocolError(
                    f"Missing required argument: {field}"
                )
        
        logger.debug(f"Arguments validated for {tool_name}")
    
    async def _execute_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute the requested tool operation.
        
        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments
            
        Returns:
            Tool execution result
        """
        # Placeholder implementation
        # Actual tool logic will be implemented in subsequent tickets
        
        if tool_name == "health_check":
            return {
                "status": "healthy",
                "timestamp": datetime.utcnow().isoformat(),
                "server": "slack-mcp-server",
                "version": "1.0.0"
            }
        
        raise ProtocolError(f"Tool not implemented: {tool_name}")
    
    async def run(self) -> None:
        """
        Run the MCP server.
        
        This method starts the server and handles incoming requests
        following the MCP protocol specification.
        """
        logger.info("Starting Slack MCP Server")
        
        try:
            # Register tool handlers
            @self.server.list_tools()
            async def list_tools() -> List[Tool]:
                """List all available tools."""
                return list(self.tools.values())
            
            @self.server.call_tool()
            async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
                """Handle tool invocation."""
                return await self.handle_tool_call(name, arguments)
            
            # Start server with stdio transport
            async with stdio_server() as (read_stream, write_stream):
                await self.server.run(
                    read_stream,
                    write_stream,
                    self.server.create_initialization_options()
                )
                
        except KeyboardInterrupt:
            logger.info("Server shutdown requested")
        except Exception as e:
            logger.error(f"Server error: {e}")
            raise SlackMCPError(f"Server failed: {e}")
        finally:
            logger.info("Slack MCP Server stopped")
    
    async def shutdown(self) -> None:
        """
        Gracefully shutdown the server.
        
        Performs cleanup operations and closes connections.
        """
        logger.info("Shutting down Slack MCP Server")
        # Cleanup operations will be added as features are implemented
        logger.info("Shutdown complete")


async def main() -> None:
    """
    Main entry point for the Slack MCP Server.
    
    Initializes and runs the server with proper error handling.
    """
    try:
        server = SlackMCPServer()
        await server.run()
    except ConfigurationError as e:
        logger.error(f"Configuration error: {e}")
        raise
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
