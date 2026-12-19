from wendding_planner.agents.workers.playlist import playlist_agent
from langchain.tools import tool, ToolRuntime
from langchain_core.messages import HumanMessage

@tool
def suggest_playlist(runtime: ToolRuntime) -> str:
    """Playlist agent curates the perfect playlist for the given genre."""
    genre = runtime.state["genre"]
    query = f"Find {genre} tracks for wedding playlist"
    response = playlist_agent.invoke({"messages": [HumanMessage(content=query)]})
    return response['messages'][-1].content
