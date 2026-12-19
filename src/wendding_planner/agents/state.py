from langchain.agents import AgentState

# Create State
class WeddingState(AgentState):
    origin: str
    destination: str
    guest_count: str
    genre: str