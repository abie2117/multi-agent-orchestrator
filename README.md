# Multi-Agent Orchestrator

A Python/FastAPI portfolio project demonstrating a bounded, plan-driven multi-agent workflow with structured Pydantic schemas, specialist agents, shared execution state, trace events, and a reviewer that always leaves final execution behind a human approval gate.

## Workflow

1. The planner returns a structured objective and a bounded list of specialist tasks.
2. Pydantic validates task types, instruction lengths, task count, and unique task IDs.
3. The orchestrator executes only the specialist tasks selected by the plan, in order, passing prior outputs as context.
4. Each specialist returns an output, confidence estimate, and warnings.
5. The reviewer evaluates the collected results. Any result below the 0.65 confidence threshold forces a negative review outcome.
6. The API returns the plan, results, review, and execution trace. External side effects are never run; human approval is always required.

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

## Reliability controls

The shared LLM boundary applies a 20-second request timeout and up to three attempts for transient connection, timeout, rate-limit, and server errors, with bounded exponential backoff. Non-transient failures and malformed JSON fail without retrying. Planner, worker, and reviewer responses are then validated against their Pydantic models.

## API

- `GET /` — health check
- `POST /orchestrate` — run the planner, selected specialists, and reviewer

Example request:

```json
{"request":"Review a delayed supplier delivery and prepare a recommended response."}
```

## Safety and limitations

This is a portfolio demonstration, not an autonomous production system. The reviewer always requires human approval and `execution_allowed` remains false. Confidence is an LLM-provided estimate, not a calibrated probability; the threshold is a conservative workflow gate, not a statistical guarantee. Specialist outputs require domain-specific validation. Durable state, observability, provider-specific structured-output modes, and real tool integrations remain production follow-ups.

## Tests

```bash
python -m pytest -q
```

Tests mock the LLM boundary and cover retry behavior, timeout-independent failure handling, malformed JSON fail-fast behavior, planner validation, plan-driven routing, low-confidence escalation, API validation, and trace state without requiring provider credentials.
