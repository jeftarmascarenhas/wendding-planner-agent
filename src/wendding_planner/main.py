from dotenv import load_dotenv

_ =load_dotenv()

from wendding_planner.agents.supervisor import coordinator
from langchain_core.messages import HumanMessage
import asyncio
from pprint import pprint

# Main function
def main() -> None:
    print("running")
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