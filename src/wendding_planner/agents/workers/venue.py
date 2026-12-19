from wendding_planner.tools.web_search import web_search_tools
from langchain.agents import create_agent

venue_agent = create_agent(
    model="gpt-6-luna",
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
 from langchain.agents import create_agent   """
)