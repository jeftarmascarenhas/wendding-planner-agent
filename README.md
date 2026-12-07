AI Agent - Wendding Planer

This is only my studies and this repostiry is in constantly evelution.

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