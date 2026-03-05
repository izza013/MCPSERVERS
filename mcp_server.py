from mcp.server.fastmcp import FastMCP
from client import call_bedrock

mcp = FastMCP("Slack Bedrock MCP")

@mcp.tool()
async def ask_ai(question: str) -> str:
    """
    Ask Bedrock LLM a question
    """
    return call_bedrock(question)