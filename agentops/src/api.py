"""FastAPI layer: the enterprise-facing entry point. A ticket posted here
runs through the full multi-agent graph and the result is persisted."""
from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.database import get_session, init_db, Ticket
from src.graph import run_ticket_through_agents

app = FastAPI(title="AgentOps", description="Multi-agent support ticket resolution")


class TicketIn(BaseModel):
    customer: str
    subject: str
    body: str


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.post("/tickets")
def create_ticket(ticket: TicketIn, session: Session = Depends(get_session)):
    result = run_ticket_through_agents(ticket.model_dump())

    record = Ticket(
        customer=ticket.customer,
        subject=ticket.subject,
        body=ticket.body,
        category=result.get("category", "general"),
        priority=result.get("priority", "medium"),
        status=result.get("status", "open"),
        resolution=result.get("resolution", ""),
    )
    session.add(record)
    session.commit()
    session.refresh(record)

    return {
        "ticket_id": record.id,
        "category": record.category,
        "priority": record.priority,
        "status": record.status,
        "resolution": record.resolution,
    }


@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int, session: Session = Depends(get_session)):
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        return {"error": "not found"}
    return {
        "ticket_id": ticket.id,
        "customer": ticket.customer,
        "subject": ticket.subject,
        "category": ticket.category,
        "priority": ticket.priority,
        "status": ticket.status,
        "resolution": ticket.resolution,
    }


@app.get("/tickets")
def list_tickets(session: Session = Depends(get_session)):
    tickets = session.query(Ticket).all()
    return [
        {
            "ticket_id": t.id,
            "subject": t.subject,
            "category": t.category,
            "priority": t.priority,
            "status": t.status,
        }
        for t in tickets
    ]
