# AgentOps — Multi-Agent Support Ticket Resolution System

AgentOps is a multi-agent AI system that automates first-line customer support
ticket resolution for a business. Instead of a single chatbot, a small team of
specialized agents collaborates through a LangGraph state machine to triage,
research, and resolve (or escalate) incoming tickets — backed by a RAG
knowledge base, a custom MCP tool server, and a SQL-backed ticketing API.

## Why this exists

Built as a portfolio project targeting AI Agent Developer roles that require:
multi-agent workflows, RAG pipelines, MCP tooling, API/SaaS integration, and
real system architecture (not just prompt scripts).

## Architecture

```
                        ┌────────────────────┐
   New Ticket  ───────▶ │   Supervisor Agent  │──── routes ────┐
   (via API)            └────────────────────┘                 │
                                  │                             ▼
                                  │                    ┌──────────────────┐
                        ┌─────────────────┐            │  Escalation path  │
                        │  Triage Agent    │            │ (human handoff)   │
                        │  - classify      │            └──────────────────┘
                        │  - set priority  │
                        └─────────────────┘
                                  │
                                  ▼
                        ┌─────────────────┐        ┌──────────────────────┐
                        │  Research Agent  │──────▶ │  RAG Knowledge Base   │
                        │  (RAG lookup)    │  query │  (ChromaDB + embed)   │
                        └─────────────────┘        └──────────────────────┘
                                  │
                                  ▼
                        ┌─────────────────┐        ┌──────────────────────┐
                        │ Resolution Agent │──────▶ │   MCP Tool Server     │
                        │  - draft answer  │  calls │  - search_kb          │
                        │  - update ticket │        │  - create_ticket      │
                        └─────────────────┘        │  - update_ticket      │
                                                     │  - escalate_ticket    │
                                                     └──────────────────────┘
                                  │
                                  ▼
                        ┌─────────────────┐        ┌──────────────────────┐
                        │   FastAPI layer  │◀──────▶│   SQLite database     │
                        │  /tickets        │        │   (tickets, history)  │
                        │  /chat           │        └──────────────────────┘
                        └─────────────────┘
```

## Stack

| Layer              | Tool                                   |
|--------------------|-----------------------------------------|
| Agent orchestration| LangGraph (multi-agent state machine)   |
| LLM                | Anthropic Claude (swappable via config) |
| RAG / Vector DB    | ChromaDB + sentence-transformers         |
| Tool exposure      | Custom MCP server (`mcp` SDK)           |
| API layer          | FastAPI                                  |
| Database           | SQLite (SQLAlchemy ORM)                 |

## How the agents work together

1. **Supervisor Agent** — receives the raw ticket, decides routing, and owns
   the LangGraph state. It's the only agent allowed to end the run.
2. **Triage Agent** — classifies the ticket (billing / technical / account /
   general) and assigns a priority (low / medium / high / urgent).
3. **Research Agent** — calls the MCP `search_kb` tool to pull relevant
   passages from the RAG knowledge base (product docs, FAQs, policies).
4. **Resolution Agent** — drafts a response grounded in the retrieved
   passages. If confidence is low or priority is urgent, it calls
   `escalate_ticket` instead of resolving.

## Project layout

```
agentops/
├── src/
│   ├── config.py           # env-driven settings
│   ├── database.py         # SQLAlchemy models + session
│   ├── knowledge_base.py   # Chroma ingestion + retrieval
│   ├── mcp_server.py       # MCP server exposing ticket + KB tools
│   ├── graph.py            # LangGraph wiring of all agents
│   ├── api.py              # FastAPI app (REST endpoints)
│   ├── main.py             # entrypoint
│   └── agents/
│       ├── state.py        # shared graph state schema
│       ├── supervisor.py
│       ├── triage_agent.py
│       ├── research_agent.py
│       └── resolution_agent.py
├── data/knowledge_base/    # sample docs the RAG agent retrieves from
├── tests/                  # smoke tests
├── requirements.txt
└── .env.example
```

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your ANTHROPIC_API_KEY
python src/main.py --ingest   # build the vector store from data/knowledge_base
uvicorn src.api:app --reload  # start the API
```

## Try it

```bash
curl -X POST http://localhost:8000/tickets \
  -H "Content-Type: application/json" \
  -d '{"customer": "jane@doe.com", "subject": "Refund not received", "body": "I cancelled 10 days ago and still no refund."}'
```

The ticket flows through the agent graph automatically and the response,
priority, and status are returned in the API response and persisted in
`tickets.db`.

## Roadmap / what I'd add next

- Slack/email connector so tickets can arrive from real channels
- CrewAI variant to compare orchestration frameworks
- Human-in-the-loop approval step before auto-closing high-priority tickets
