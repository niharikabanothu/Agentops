"""Shared state passed between agent nodes in the LangGraph graph."""
from typing import TypedDict, Optional


class TicketState(TypedDict, total=False):
    ticket_id: int
    customer: str
    subject: str
    body: str

    category: str          # set by triage_agent
    priority: str           # set by triage_agent

    kb_hits: list[dict]     # set by research_agent

    resolution: str         # set by resolution_agent
    confidence: float       # set by resolution_agent
    status: str              # "resolved" | "escalated"

    next_step: Optional[str]  # used by supervisor for routing
