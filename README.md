# Multi-Agent Orchestrator

A Python demonstration of a controlled multi-agent workflow: a planner proposes tasks, specialist agents produce structured results, and a reviewer checks the outcome before any action is approved.

## Architecture

- **Planner:** turns an operational request into a structured plan.
- **Specialists:** research, validate, analyze, and draft.
- **Shared state:** records task results and an execution trace.
- **Reviewer:** checks completeness and policy conditions.
- **Human approval:** the demo does not execute external side effects.

## Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Set an API key in `.env`. Never commit secrets.

## API

- `GET /` — service status
- `POST /orchestrate` — run the example operational triage workflow

## Safety and limitations

This is a portfolio reference implementation, not an autonomous production agent. Specialist steps are deliberately bounded; confidence values are estimates, not calibrated probabilities. No payment, posting, messaging, or other external side effect is performed. Production use would require durable state, retries, tool permissions, audit controls, evaluation, and human approval.

## Tests

```bash
pytest
```
