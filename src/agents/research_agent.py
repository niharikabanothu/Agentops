"""Research Agent: retrieves relevant knowledge-base passages for a ticket."""
from src.agents.state import TicketState
from src.knowledge_base import search_knowledge_base


def research_agent(state: TicketState) -> TicketState:
    query = f"{state['subject']} {state['body']}"
    hits = search_knowledge_base(query, top_k=3)
    return {**state, "kb_hits": hits}
