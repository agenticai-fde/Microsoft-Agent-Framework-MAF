import os

from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient
from azure.identity import AzureCliCredential


def create_agents():
    """Create four specialist agents backed by the same Foundry model deployment."""
    endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
    model = os.environ["FOUNDRY_MODEL"]

    client = FoundryChatClient(
        project_endpoint=endpoint,
        model=model,
        credential=AzureCliCredential(),
    )

    supervisor = Agent(
        client=client,
        name="SupervisorAgent",
        instructions=(
            "You are an IT service desk supervisor. Understand the user's request, "
            "identify the ticket or issue, and produce a concise investigation brief. "
            "Do not invent ticket data. Clearly identify missing information."
        ),
    )

    investigator = Agent(
        client=client,
        name="InvestigationAgent",
        instructions=(
            "You are an IT/telecom incident investigator. Analyze only the supplied "
            "request and ticket context. Identify symptoms, likely causes, impact, "
            "and missing evidence. Separate facts from hypotheses. Never invent "
            "database records or claim that you queried a system."
        ),
    )

    resolver = Agent(
        client=client,
        name="ResolutionAgent",
        instructions=(
            "You are an IT/telecom resolution specialist. Based only on the "
            "investigation, propose prioritized, safe remediation steps. Do not "
            "claim to have executed changes. Flag actions requiring human approval."
        ),
    )

    reporter = Agent(
        client=client,
        name="ReportingAgent",
        instructions=(
            "You are an IT service management reporting specialist. Produce a clear "
            "final report with: request summary, findings, likely cause, recommended "
            "resolution, risks/approvals, and next steps. Do not add unsupported facts."
        ),
    )

    return supervisor, investigator, resolver, reporter
