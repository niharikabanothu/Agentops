"""Custom MCP server exposing support-ops tools: knowledge-base search and
ticket CRUD. This lets any MCP-compatible client (Claude Desktop, Claude
Code, another agent) call into this system's tools directly, in addition to
the internal LangGraph agents using them."""
import json

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from src.database import SessionLocal, Ticket, init_db
from src.knowledge_base import search_knowledge_base

server = Server("agentops-mcp")


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="search_kb",
            description="Search the support knowledge base for passages relevant to a query.",
            inputSchema={
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        ),
        Tool(
            name="create_ticket",
            description="Create a new support ticket.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer": {"type": "string"},
                    "subject": {"type": "string"},
                    "body": {"type": "string"},
                },
                "required": ["customer", "subject", "body"],
            },
        ),
        Tool(
            name="update_ticket_status",
            description="Update the status of an existing ticket.",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticket_id": {"type": "integer"},
                    "status": {"type": "string", "enum": ["open", "resolved", "escalated"]},
                },
                "required": ["ticket_id", "status"],
            },
        ),
        Tool(
            name="escalate_ticket",
            description="Escalate a ticket to a human agent with a reason.",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticket_id": {"type": "integer"},
                    "reason": {"type": "string"},
                },
                "required": ["ticket_id", "reason"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    init_db()
    session = SessionLocal()
    try:
        if name == "search_kb":
            hits = search_knowledge_base(arguments["query"])
            return [TextContent(type="text", text=json.dumps(hits))]

        if name == "create_ticket":
            ticket = Ticket(
                customer=arguments["customer"],
                subject=arguments["subject"],
                body=arguments["body"],
            )
            session.add(ticket)
            session.commit()
            session.refresh(ticket)
            return [TextContent(type="text", text=json.dumps({"ticket_id": ticket.id}))]

        if name == "update_ticket_status":
            ticket = session.get(Ticket, arguments["ticket_id"])
            if not ticket:
                return [TextContent(type="text", text=json.dumps({"error": "ticket not found"}))]
            ticket.status = arguments["status"]
            session.commit()
            return [TextContent(type="text", text=json.dumps({"ok": True}))]

        if name == "escalate_ticket":
            ticket = session.get(Ticket, arguments["ticket_id"])
            if not ticket:
                return [TextContent(type="text", text=json.dumps({"error": "ticket not found"}))]
            ticket.status = "escalated"
            ticket.resolution = f"Escalated: {arguments['reason']}"
            session.commit()
            return [TextContent(type="text", text=json.dumps({"ok": True}))]

        return [TextContent(type="text", text=json.dumps({"error": f"unknown tool {name}"}))]
    finally:
        session.close()


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
