from wendding_planner.agents.workers.travel import travel_agent
from langchain.tools import tool, ToolRuntime
from langchain_core.messages import HumanMessage

@tool
async def search_flights(runtime: ToolRuntime) -> str:
    """Travel agent searches for flights to the desired destination wedding location."""
    origin = runtime.state["origin"]
    destination = runtime.state["destination"]
    response = await travel_agent.ainvoke({"messages": [HumanMessage(content=f"Find flights from {origin} to {destination}")]})
    return response["messages"][-1].content