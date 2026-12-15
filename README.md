# Microsoft Agent Framework + Microsoft Foundry: Multi-Agent IT Ticket System

A starter multi-agent application built with Python, Microsoft Agent Framework, and a model deployment in Microsoft Foundry.

## Agents

1. **SupervisorAgent** — understands the request and creates an investigation brief.
2. **InvestigationAgent** — analyzes supplied ticket evidence and identifies likely causes.
3. **ResolutionAgent** — recommends safe remediation and flags approval requirements.
4. **ReportingAgent** — prepares the final report.

All agents share one `FoundryChatClient` configured with your Foundry project endpoint and model deployment. The workflow is orchestrated in Python using Agent Framework agents.

## Architecture

```text
Client
  |
  v
FastAPI
  |
  v
Python orchestrator
  |
  +--> SupervisorAgent
  |
  +--> InvestigationAgent
  |
  +--> ResolutionAgent
  |
  +--> ReportingAgent
  |
  v
Microsoft Foundry model deployment
```

This starter intentionally does not connect to a database or execute ticket updates. It analyzes only the request and context supplied to it. Add authenticated database tools and approval gates before enabling real ticket operations.

## Prerequisites

- Python 3.11+
- A Microsoft Foundry project using the Agent Service V2 project endpoint
- A deployed model in that project
- Azure CLI installed and authenticated
- Permission for your signed-in identity to invoke the Foundry project/model

## Quick start: run in the terminal

If your Foundry project and model already exist, run these commands from the project folder. Sections 1–5 explain each step.

**Windows PowerShell**

```powershell
cd path\to\microsoft_agent_framework_multiagent

# 1. Create and activate a virtual environment (first time only for venv + install)
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass   # only if Activate.ps1 is blocked
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Configure: copy the template, then edit .env with your endpoint and model name
Copy-Item .env.example .env

# 3. Sign in to Azure (the app authenticates with your Azure CLI login)
az login

# 4a. Run the four-agent workflow once on a sample ticket
python run_demo.py

# 4b. Or start the API server
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**macOS / Linux / Git Bash**

```bash
cd path/to/microsoft_agent_framework_multiagent
python -m venv .venv
source .venv/bin/activate          # Git Bash on Windows: source .venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env               # then edit .env
az login
python run_demo.py                 # or: uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

When you come back later, you only need to activate the venv (`.\.venv\Scripts\Activate.ps1`) and run step 4a or 4b. To stop the server, press `Ctrl+C`.

## 1. Configure Microsoft Foundry

In the Microsoft Foundry portal:

1. Open your Foundry project.
2. Deploy a supported chat model.
3. Copy the **project endpoint** (not the model catalog URL and not a legacy Azure OpenAI endpoint).
4. Record the exact model deployment name.

Create `.env` from `.env.example` and fill in:

```env
FOUNDRY_PROJECT_ENDPOINT=https://YOUR-RESOURCE.services.ai.azure.com/api/projects/YOUR-PROJECT
FOUNDRY_MODEL=YOUR-DEPLOYMENT-NAME
```

Keep `.env` private. Never commit credentials or secrets.

## 2. Sign in

```powershell
az login
az account show
```

The sample uses `AzureCliCredential`, so it uses the Azure CLI identity. Ensure that identity has the required project/model permissions.

## 3. Create the Python environment

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If you use another supported Python version, replace `py -3.11` accordingly.

## 4. Run the multi-agent CLI demo

```powershell
python run_demo.py
```

## 5. Run the FastAPI service

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open:

- API docs: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

### Call it from Swagger (browser)

1. Open http://127.0.0.1:8000/docs.
2. Expand **POST /tickets/analyze** and click **Try it out**.
3. Replace the request body with the example below and click **Execute**.

```json
{
  "request": "Investigate intermittent internet connectivity for customer CUST-1001.",
  "ticket_context": "Ticket: TCK-2001\nCustomer: CUST-1001\nService: Broadband\nPriority: High\nDescription: Connection drops several times each day.\nStatus: Open"
}
```

| Field | Required | What to put |
|---|---|---|
| `request` | Yes (at least 5 characters) | The problem you want analyzed, in plain English. |
| `ticket_context` | No | Ticket, customer and service details. The agents use only what you supply here and do not invent data. If it's empty, they list what's missing. |

Inside JSON strings, write line breaks as `\n`. A real line break inside a string makes the JSON invalid.

The response contains one section per agent: supervisor, investigation, resolution and final report.

### Call it from a second terminal

Keep the server running, open a new terminal, and run one of the following.

PowerShell:

```powershell
$body = @{
  request = "Investigate intermittent internet connectivity for customer CUST-1001."
  ticket_context = "Ticket TCK-2001; broadband service; high priority; connection drops several times daily; status open."
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/tickets/analyze" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

Bash / Git Bash (curl):

```bash
curl -X POST http://127.0.0.1:8000/tickets/analyze \
  -H "Content-Type: application/json" \
  -d '{"request": "Investigate intermittent internet connectivity for customer CUST-1001.", "ticket_context": "Ticket TCK-2001; broadband; high priority; drops several times daily; status open."}'
```

Health check:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health    # PowerShell
curl http://127.0.0.1:8000/health                 # bash
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'agent_framework'` | The venv isn't active, or the install didn't finish. Activate `.venv` and run `pip install -r requirements.txt` again. |
| `Unable to copy ... venvlauncher.exe` or `WinError 32 ... being used by another process` | Another process (a running app, a second terminal, or antivirus) is using `.venv`. Close it and retry. If that doesn't work, delete `.venv` and recreate it. |
| `Activate.ps1 cannot be loaded because running scripts is disabled` | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again. |
| `Missing environment variables: FOUNDRY_PROJECT_ENDPOINT, FOUNDRY_MODEL` | `.env` is missing or empty. Copy `.env.example` to `.env` and fill in both values. |
| `AzureCliCredential` / authentication errors | Run `az login`, and use `az login --tenant <tenant-id>` if the Foundry project is in another tenant. Check `az account show`. |
| `401` / `403` from Foundry | Your signed-in identity needs a role on the Foundry project, such as **Azure AI User**. |
| `404` / deployment not found | `FOUNDRY_MODEL` must be the exact deployment name, and the endpoint must be the project endpoint (`.../api/projects/<project>`). |
| `502 Agent workflow failed: ...` from the API | Read the message after the colon. It's usually one of the auth, endpoint or model errors above. |

## 6. Important production work before deployment

- Add authentication and authorization to FastAPI.
- Add Supabase access through narrowly scoped, parameterized tools.
- Enforce customer/tenant-level row access; never trust a customer ID supplied by the LLM.
- Require human approval for ticket closure, refunds, service changes, or other consequential actions.
- Add timeouts, retries, rate limits, structured logs, tracing, and model usage monitoring.
- Store secrets in Azure Key Vault or managed application configuration, not in source control.
- Add tests and deploy the API to Azure Container Apps.

## Notes

This is a sequential multi-agent starter: the Python orchestrator explicitly calls the four Agent Framework agents in order. It is deliberately easy to inspect and debug. The next iteration can replace the manual orchestration with a graph-based Agent Framework workflow and add real Supabase/MCP tools.
