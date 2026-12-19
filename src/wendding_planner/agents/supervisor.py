from wendding_planner.agents.state import WeddingState
from langchain.agents import create_agent
from wendding_planner.tools.search_flights import search_flights
from wendding_planner.tools.search_venues import search_venues
from wendding_planner.tools.suggest_playlist import suggest_playlist
from wendding_planner.tools.update_state import update_state


coordinator = create_agent(
    model="gpt-6-luna",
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