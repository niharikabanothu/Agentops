"""Supervisor Agent: owns the run and decides routing between agents."""
from src.agents.state import TicketState


def supervisor(state: TicketState) -> TicketState:
    """The supervisor is a lightweight pass-through node. It exists as the
    single named entry/exit point in the graph so the routing logic is easy
    to extend later (e.g. re-routing back to research if resolution needs
    more context)."""
    return state


def route_after_resolution(state: TicketState) -> str:
    """Conditional edge: end the graph either way, but this is where you'd
    add a loop-back to research_agent if you wanted iterative refinement."""
    return "end"
