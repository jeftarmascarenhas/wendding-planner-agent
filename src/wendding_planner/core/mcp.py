from langchain.agents.middleware.tool_retry import ToolRetryMiddleware
from mcp.shared.exceptions import MCPError
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from langchain_core.tools import BaseTool
from langchain.mcp import MCPAdapter
from wendding_planner.core.config import MCP_CONFIG, RETRYABLE_MCP_CODES

def should_retry_mcp_error(exc: Exception) -> bool:
    """Retry transient MCP errors (-32603) and network failures; skip non-retryable codes."""
    if isinstance(exc, MCPError):
        return exc.error.code in RETRYABLE_MCP_CODES
    return True

def get_mcp_retry_middleware(max_retries: int = 2) -> ToolRetryMiddleware:
    """Create retry middleware (max_retries=2 gives 3 total attempts with exponential backoff)."""
    return ToolRetryMiddleware(
        max_retries=max_retries,
        backoff_factor=2.0,
        initial_delay=1.0,
        jitter=False,
        retry_on=should_retry_mcp_error,
        on_failure=lambda exc: f"Tool call failed {exc}"
    )

@asynccontextmanager
async def mcp_session(name_text: str) -> AsyncIterator[tuple[list[BaseTool], ToolRetryMiddleware]]:
    print("Chegou: ", name_text)
    async with MCPAdapter(MCP_CONFIG) as adapter:
        tools = await adapter.list_tools()
        middleware = get_mcp_retry_middleware(max_retries=2)
        yield tools, middleware

async def inspect_mcp() -> None:
    async with mcp_session() as (tools, middleware):
        print(f"Loaded {len(tools)} tools \n")
        for tool in tools:
            print(f"- Name: {tool.name}")
            print(f"- Description: {tool.description}")
            print(f"- Args: {tool.args}")
        print(f"Middleware:  {middleware}")

async def load_mcp_resources() -> tuple[list[BaseTool], ToolRetryMiddleware]:
    async with mcp_session(name_text="Meu Parametro") as (tools, middleware):
       return tools, middleware