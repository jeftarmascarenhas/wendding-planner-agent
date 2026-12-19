from langchain_tavily import TavilySearch

# Tavily
web_search_tools = TavilySearch(
    max_results=5,
    topic="general",
)