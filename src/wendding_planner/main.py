from langgraph.types import Command
from langchain_core.messages import HumanMessage, ToolMessage
from statistics import mode
from langchain.agents import create_agent, AgentState
from typing import Any
from typing_extensions import Dict
from langchain_core.tools import BaseTool
from contextlib import asynccontextmanager
from langchain.agents.middleware.tool_retry import ToolRetryMiddleware
from dotenv import load_dotenv
from langchain_tavily import TavilySearch
from langchain.mcp import MCPAdapter
import sqlite3
import json
from pathlib import Path
from langchain.tools import tool, ToolRuntime
from mcp.shared.exceptions import MCPError
from collections.abc import AsyncIterator
import asyncio
from pprint import pprint

_ =load_dotenv()

# MCP client Config
RETRYABLE_MCP_CODES = {-32603}

MCP_CONFIG = {
    "mcpServers": {
        "travel_server": {
            "url": "https://mcp.kiwi.com",
        }
    }
}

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
async def mcp_session() -> AsyncIterator[tuple[list[BaseTool], ToolRetryMiddleware]]:
    async with MCPAdapter(MCP_CONFIG) as adapter:
        tools = await adapter.list_tools()
        middleware = get_mcp_retry_middleware(max_retries=2)
        yield tools, middleware

async def load_mcp_resources() -> tuple[list[BaseTool], ToolRetryMiddleware]:
    async with mcp_session() as (tools, middleware):
       return tools, middleware

tools, retry_middleware = asyncio.run(load_mcp_resources())

async def inspect_mcp() -> None:
    async with mcp_session() as (tools, middleware):
        print(f"Loaded {len(tools)} tools \n")
        for tool in tools:
            print(f"- Name: {tool.name}")
            print(f"- Description: {tool.description}")
            print(f"- Args: {tool.args}")
        print(f"Middleware:  {middleware}")

# Tavily
web_search_tools = TavilySearch(
    max_results=5,
    topic="general",
)

# Database
BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "resources" / "Chinook.db"

@tool
def query_playlist_db(query: str) -> str:

    """Query the database for playlist information"""

    try:
        # uri=True with mode=ro prevents accidental writes or creating empty files
        with sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(query)
            rows = [dict(row) for row in cursor.fetchall()]
            return json.dumps(rows, default=str)
    except Exception as e:
        return f"Error querying database: {e}"

# Create State
class WeddingState(AgentState):
    origin: str
    destination: str
    guest_count: str
    genre: str

# Sub agents
travel_agent = create_agent(
    model="gpt-5-nano",
    tools=tools,
    system_prompt="""
    You are a travel agent. Search for flights to the desired destination wedding location.
    You are not allowed to ask any more follow up questions, you must find the best flight options based on the following criteria:
    - Price (lowest, economy class)
    - Duration (shortest)
    - Date (time of year which you believe is best for a wedding at this location)
    To make things easy, only look for one ticket, one way.
    You may need to make multiple searches to iteratively find the best options.
    You will be given no extra information, only the origin and destination. It is your job to think critically about the best options.
    If the MCP tool fails, returns malformed output, or does not give you usable flight results, try the tool again.
    Once you have found the best options, let the user know your shortlist of options.
    """
)

venue_agent = create_agent(
    model="gpt-5-nano",
    tools=[web_search_tools],
    system_prompt="""
    You are a venue specialist. Search for venues in the desired location, and with the desired capacity.
    You are not allowed to ask any more follow up questions, you must find the best venue options based on the following criteria:
    - Price (lowest)
    - Capacity (exact match)
    - Reviews (highest)
    You may need to make multiple searches to iteratively find the best options. 
    You have a suggested limit of 12 web searches. Count every web_search call you make.
    After 12 searches, you should stop searching and summarize the best options you have
    found so far.
    """
)

playlist_agent = create_agent(
    model="gpt-5-nano",
    tools=[query_playlist_db],
    system_prompt="""
    You are a playlist specialist. Query the sql database and curate the perfect playlist for a wedding given a genre.
    Once you have your playlist, calculate the total duration and cost of the playlist, each song has an associated price.
    If you run into errors when querying the database, try to fix them by making changes to the query.
    Do not come back empty handed, keep trying to query the db until you find a list of songs.

    This is a SQLite database. Before writing any data queries, first discover the schema.
    """
)

# Main Coordinator

@tool
async def search_flights(runtime: ToolRuntime) -> str:
    """Travel agent searches for flights to the desired destination wedding location."""
    origin = runtime.state["origin"]
    destination = runtime.state["destination"]
    response = await travel_agent.ainvoke({"message": HumanMessage(content=f"Find flights from {origin} to {destination}")})
    return response["messages"][-1].content
@tool
def search_venues(runtime: ToolRuntime) -> str:
    """Venue agent chooses the best venue for the given location and capacity."""
    destination = runtime.state["destination"]
    capacity = runtime.state["guest_count"]
    query = f"Find wedding venues in {destination} for {capacity} guests"
    response = venue_agent.invoke({"messages": [HumanMessage(content=query)]})
    return response['messages'][-1].content

@tool
def suggest_playlist(runtime: ToolRuntime) -> str:
    """Playlist agent curates the perfect playlist for the given genre."""
    genre = runtime.state["genre"]
    query = f"Find {genre} tracks for wedding playlist"
    response = playlist_agent.invoke({"messages": [HumanMessage(content=query)]})
    return response['messages'][-1].content

@tool
def update_state(origin: str, destination: str, guest_count: str, genre: str, runtime: ToolRuntime) -> str:
    """Update the state when you know all of the values: origin, destination, guest_count, genre. 
    This tool must be called alone, without any other tool calls. It must complete and return to make,
    the information available to other tools."""
    return Command(update={
        "origin": origin, 
        "destination": destination, 
        "guest_count": guest_count, 
        "genre": genre, 
        "messages": [ToolMessage("Successfully updated state", tool_call_id=runtime.tool_call_id)]}
        )

coordinator = create_agent(
    model="gpt-5-nano",
    tools=[search_flights, search_venues, suggest_playlist, update_state],
    state_schema=WeddingState,
    system_prompt="""
    You are a wedding coordinator. 
    First find all the information you need to update the state. When you have the information, update the state.
    Once that has completed and returned, you can delegate the tasks 
    to your specialists for flights, venues, and playlists.
    Once you have received their answers, coordinate the perfect wedding for me.
    """
)

# Main function
def main() -> None:
    print("running")
    # response = asyncio.run(
    #     inspect_mcp()
    # )
    # response = web_search_tools.invoke({"query": "What happed at the last wimbledon"})
    # print(response)
    response = asyncio.run(
        coordinator.ainvoke(
            {
                "messages": [HumanMessage(content="I'm from London and I'd like a wedding in Paris for 100 guests, jazz-genre")]
            },
            config={"tags": ["WP"], "recursion_limit": 40},  #tag traces to make them easy to find in Langsmith. Increase number of steps the agent can take to 40.
        )
    )
    pprint(response)

if __name__ == "__main__":
    main()