import asyncio
from dotenv import load_dotenv
from app.orchestrator import run_ticket_workflow

load_dotenv()

async def main():
    result = await run_ticket_workflow(
        user_request="Investigate intermittent internet connectivity for customer CUST-1001.",
        ticket_context=(
            "Ticket: TCK-2001\n"
            "Customer: CUST-1001\n"
            "Service: Broadband\n"
            "Priority: High\n"
            "Description: Connection drops several times each day.\n"
            "Status: Open"
        ),
    )

    for section, content in result.items():
        print(f"\\n{'=' * 18} {section.upper()} {'=' * 18}\\n")
        print(content)

if __name__ == "__main__":
    asyncio.run(main())
