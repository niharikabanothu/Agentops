"""Triage Agent: classifies ticket category and assigns priority."""
import json

from src.agents.llm import get_llm
from src.agents.state import TicketState

VALID_CATEGORIES = {"billing", "technical", "account", "general"}
VALID_PRIORITIES = {"low", "medium", "high", "urgent"}

_PROMPT = """You triage customer support tickets for a SaaS company.

Ticket subject: {subject}
Ticket body: {body}

Classify the ticket and respond with ONLY a JSON object, no other text:
{{"category": one of {categories}, "priority": one of {priorities}}}

Priority guide: urgent = security/data loss/payment failures, high = billing
disputes or repeated issues, medium = general how-to/minor bugs, low =
feature requests/feedback."""


def triage_agent(state: TicketState) -> TicketState:
    llm = get_llm()
    prompt = _PROMPT.format(
        subject=state["subject"],
        body=state["body"],
        categories=sorted(VALID_CATEGORIES),
        priorities=sorted(VALID_PRIORITIES),
    )
    response = llm.invoke(prompt)
    raw = response.content if isinstance(response.content, str) else str(response.content)

    try:
        parsed = json.loads(raw.strip().strip("`"))
        category = parsed.get("category", "general")
        priority = parsed.get("priority", "medium")
    except (json.JSONDecodeError, AttributeError):
        category, priority = "general", "medium"

    if category not in VALID_CATEGORIES:
        category = "general"
    if priority not in VALID_PRIORITIES:
        priority = "medium"

    return {**state, "category": category, "priority": priority}
