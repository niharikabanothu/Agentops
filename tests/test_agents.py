"""Smoke tests. Run with: pytest tests/
Note: tests that call the LLM require ANTHROPIC_API_KEY to be set.
"""
from src.knowledge_base import ingest_knowledge_base, search_knowledge_base


def test_ingest_and_search():
    count = ingest_knowledge_base()
    assert count > 0

    hits = search_knowledge_base("how long do refunds take")
    assert len(hits) > 0
    assert any("refund" in h["text"].lower() for h in hits)


def test_triage_state_defaults():
    from src.agents.state import TicketState

    state: TicketState = {"customer": "a@b.com", "subject": "s", "body": "b"}
    assert state["customer"] == "a@b.com"
