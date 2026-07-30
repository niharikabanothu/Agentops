"""CLI entrypoint. Use --ingest to build the vector store, or run a ticket
straight through the agent graph from the command line for a quick smoke test."""
import argparse

from src.database import init_db
from src.knowledge_base import ingest_knowledge_base
from src.graph import run_ticket_through_agents


def main() -> None:
    parser = argparse.ArgumentParser(description="AgentOps CLI")
    parser.add_argument("--ingest", action="store_true", help="Build the RAG vector store")
    parser.add_argument("--demo", action="store_true", help="Run one demo ticket through the agents")
    args = parser.parse_args()

    init_db()

    if args.ingest:
        count = ingest_knowledge_base()
        print(f"Ingested {count} chunks into the vector store.")

    if args.demo:
        demo_ticket = {
            "customer": "jane@doe.com",
            "subject": "Refund not received",
            "body": "I cancelled my subscription 10 days ago and still haven't received my refund.",
        }
        result = run_ticket_through_agents(demo_ticket)
        print(result)


if __name__ == "__main__":
    main()
