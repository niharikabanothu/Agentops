"""Wires the Supervisor, Triage, Research, and Resolution agents into a
single LangGraph state machine."""
from langgraph.graph import StateGraph, END

from src.agents.state import TicketState
from src.agents.supervisor import supervisor, route_after_resolution
from src.agents.triage_agent import triage_agent
from src.agents.research_agent import research_agent
from src.agents.resolution_agent import resolution_agent


def build_graph():
    graph = StateGraph(TicketState)

    graph.add_node("supervisor", supervisor)
    graph.add_node("triage", triage_agent)
    graph.add_node("research", research_agent)
    graph.add_node("resolve", resolution_agent)

    graph.set_entry_point("supervisor")
    graph.add_edge("supervisor", "triage")
    graph.add_edge("triage", "research")
    graph.add_edge("research", "resolve")
    graph.add_conditional_edges(
        "resolve", route_after_resolution, {"end": END}
    )

    return graph.compile()


def run_ticket_through_agents(ticket: dict) -> dict:
    """Runs a raw ticket dict through the compiled agent graph and returns
    the final state (category, priority, resolution, status, etc.)."""
    app = build_graph()
    initial_state: TicketState = {
        "customer": ticket["customer"],
        "subject": ticket["subject"],
        "body": ticket["body"],
    }
    final_state = app.invoke(initial_state)
    return dict(final_state)
