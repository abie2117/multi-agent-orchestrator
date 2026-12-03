# Multi-Agent Orchestrator

A Python/FastAPI portfolio project demonstrating a bounded multi-agent workflow with a planner, specialist agents, shared execution state, trace events, and a reviewer that always leaves final execution behind a human approval gate.

## Workflow

1. The planner turns the incoming request into a structured task plan.
2. Specialist agents handle research, validation, analysis, or drafting tasks.
3. Each result includes an output, confidence estimate, and warnings.
4. The reviewer evaluates the collected results.
5. The API returns the plan, results, review, and execution trace. External side effects are never run.

## Stack

Python, FastAPI, Pydantic, OpenAI or Anthropic API, pytest.

## Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Set `LLM_PROVIDER=openai` or `anthropic` and configure the matching API key in `.env`. Never commit credentials.

## API

- `GET /` — health check
- `POST /orchestrate` — run the planner, specialists, and reviewer

Example request:

```json
{"request":"Review a delayed supplier delivery and prepare a recommended response."}
```

## Safety and limitations

This is a portfolio demonstration, not an autonomous production system. The reviewer always requires human approval and `execution_allowed` remains false. Confidence is an LLM-provided estimate, not a calibrated probability. Specialist outputs require domain-specific validation. Durable state, retries, rate limits, provider-specific structured-output validation, and real tool integrations are production follow-ups.

## Tests

```bash
python -m pytest -q
```
