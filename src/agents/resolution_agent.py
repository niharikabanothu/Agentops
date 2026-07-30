"""Resolution Agent: drafts a grounded response, or decides to escalate."""
import json

from src.agents.llm import get_llm
from src.agents.state import TicketState

_PROMPT = """You are a support resolution assistant. Draft a reply to the
customer using ONLY the context passages below. If the context does not
contain enough information to confidently resolve the issue, or the ticket
priority is urgent, set "escalate" to true instead of drafting a full answer.

Ticket subject: {subject}
Ticket body: {body}
Priority: {priority}

Context passages:
{context}

Respond with ONLY a JSON object, no other text:
{{"resolution": "<drafted reply, or empty string if escalating>",
  "confidence": <float 0.0-1.0>,
  "escalate": <true/false>}}"""


def resolution_agent(state: TicketState) -> TicketState:
    llm = get_llm()
    context = "\n\n".join(
        f"[{hit['source']}] {hit['text']}" for hit in state.get("kb_hits", [])
    ) or "No relevant context found."

    prompt = _PROMPT.format(
        subject=state["subject"],
        body=state["body"],
        priority=state.get("priority", "medium"),
        context=context,
    )
    response = llm.invoke(prompt)
    raw = response.content if isinstance(response.content, str) else str(response.content)

    try:
        parsed = json.loads(raw.strip().strip("`"))
        resolution = parsed.get("resolution", "")
        confidence = float(parsed.get("confidence", 0.0))
        escalate = bool(parsed.get("escalate", False))
    except (json.JSONDecodeError, AttributeError, ValueError):
        resolution, confidence, escalate = "", 0.0, True

    # Hard policy rule: urgent tickets or low-confidence drafts always escalate,
    # regardless of what the model decided.
    if state.get("priority") == "urgent" or confidence < 0.7:
        escalate = True

    status = "escalated" if escalate else "resolved"

    return {
        **state,
        "resolution": resolution,
        "confidence": confidence,
        "status": status,
    }
