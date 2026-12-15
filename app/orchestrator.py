from app.agents import create_agents


def response_text(response) -> str:
    """Convert an Agent Framework response to printable text."""
    return str(response)


async def run_ticket_workflow(user_request: str, ticket_context: str = "") -> dict:
    supervisor, investigator, resolver, reporter = create_agents()

    context = ticket_context.strip() or "No ticket record or database context was supplied."

    # 1. Supervisor interprets the incoming request.
    supervisor_result = await supervisor.run(
        f"User request:\n{user_request}\n\nAvailable ticket context:\n{context}"
    )
    supervisor_text = response_text(supervisor_result)

    # 2. Investigator analyzes the supervisor's brief and supplied evidence.
    investigation_result = await investigator.run(
        f"Supervisor brief:\n{supervisor_text}\n\n"
        f"Original user request:\n{user_request}\n\n"
        f"Available ticket context:\n{context}"
    )
    investigation_text = response_text(investigation_result)

    # 3. Resolver recommends actions; it does not execute changes.
    resolution_result = await resolver.run(
        f"Investigation findings:\n{investigation_text}\n\n"
        "Recommend safe, prioritized remediation. Identify any approval needed."
    )
    resolution_text = response_text(resolution_result)

    # 4. Reporting agent creates the final user-facing report.
    report_result = await reporter.run(
        f"Original request:\n{user_request}\n\n"
        f"Supervisor assessment:\n{supervisor_text}\n\n"
        f"Investigation:\n{investigation_text}\n\n"
        f"Resolution recommendations:\n{resolution_text}"
    )
    report_text = response_text(report_result)

    return {
        "supervisor": supervisor_text,
        "investigation": investigation_text,
        "resolution": resolution_text,
        "final_report": report_text,
    }
