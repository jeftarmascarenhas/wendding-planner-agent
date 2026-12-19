AI Agent - Wendding Planer

This is only my studies and this repostiry is in constantly evelution.

## Getting started

### Requirements
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Python 3.12 or newer (uv can install it for you)
- An [OpenAI](https://platform.openai.com/api-keys) API key
- A [Tavily](https://app.tavily.com) API key, used to search for venues
- Internet access, since flights are searched through the Kiwi MCP server (`https://mcp.kiwi.com`)

### Installation
```bash
git clone https://github.com/jeftarmascarenhas/wendding-planner-agent.git
cd wendding-planner-agent
uv sync
cp .env.example .env
```

Then fill in `.env`. Only `OPENAI_API_KEY` and `TAVILY_API_KEY` are required. To trace the agents in LangSmith, also set the `LANGSMITH_*` variables.

The playlist agent reads from `src/wendding_planner/resources/Chinook.db`, a SQLite database that is already included in the repository.

### Running
```bash
uv run wendding-planner
```

The request is currently hardcoded in `src/wendding_planner/main.py` (a wedding in Paris for 100 guests, coming from London, with jazz music). Edit that message to try other scenarios. The run prints the full agent state, including all messages, and calls paid APIs.

## Supervisor Agent and subagents Architecture
This pattern, a supervisor agent coordinates specialized subagents by calling them as tools. The main agent maintains conversation context while subagents remain stateless.

**Important:** I could use Deep Agent to implement the same agentic application. Deep Agents provides an out-of-the-box implementation for adding subagents with just a few lines of code.

```mermaid
flowchart LR
    User(["User Request"])
    Main["Main Agent<br/>Wedding Coordinator<br/><i>(WeddingState &amp; update_state)</i>"]
    SubA["Subagent A<br/>Travel Agent<br/><i>(search_flights)</i>"]
    SubB["Subagent B<br/>Venue Specialist<br/><i>(search_venues)</i>"]
    SubC["Subagent C<br/>Playlist Specialist<br/><i>(suggest_playlist)</i>"]
    Final(["Final Response"])

    User --> Main

    Main <--> SubA
    Main --> SubB
    SubB --> Main
    Main <--> SubC

    Main --> Final

    classDef io fill:#ffffff,stroke:#0b63ce,stroke-width:3px,color:#0b63ce
    classDef main fill:#ffffff,stroke:#e53935,stroke-width:3px,color:#e53935
    classDef sub fill:#ffffff,stroke:#8e949b,stroke-width:2.5px,color:#6c727a

    class User,Final io
    class Main main
    class SubA,SubB,SubC sub
```

## How it works
The main agent decides which subagents to invoke, what input to provide, and how to combine results. Subagents don't remember past interactions. This architecture provides centralized control where all routing pass through the main agent, which can invoke multiple subagents in parallel.

## Best for
Application with multiple distinc domains where you need centralized workflow control and subagents don't need to converse directly with users.
Examples include **personal assistants** that coodirnate calendar, email, and CRM operations, or research systems that **delegate** to **especialize** domain experts.

## Key tradeoff
Adds one extra model call per interaction because results must flow back through the main anget. This overhead provides centralized control and context isolation, but costs latancy and tokens.


All information comes from Langchaing documentation.