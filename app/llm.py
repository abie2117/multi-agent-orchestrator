import json
import os
import time

from app.config import PROVIDER, OPENAI_MODEL, ANTHROPIC_MODEL

MAX_ATTEMPTS = 3
REQUEST_TIMEOUT_SECONDS = 20.0


def _is_transient(error: Exception) -> bool:
    """Recognize retryable transport, timeout, rate-limit, and server failures."""
    name = type(error).__name__
    if name in {"APIConnectionError", "APITimeoutError", "RateLimitError", "InternalServerError", "ConnectError", "ReadTimeout", "TimeoutException"}:
        return True
    status = getattr(error, "status_code", None)
    return status in {408, 409, 429} or (isinstance(status, int) and status >= 500)


def _with_retries(operation):
    for attempt in range(MAX_ATTEMPTS):
        try:
            return operation()
        except Exception as error:
            if not _is_transient(error) or attempt == MAX_ATTEMPTS - 1:
                raise
            time.sleep(0.5 * (2 ** attempt))


def complete_json(system_prompt: str, user_prompt: str) -> dict:
    if PROVIDER == "anthropic":
        import anthropic

        client = anthropic.Anthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY"),
            timeout=REQUEST_TIMEOUT_SECONDS,
        )

        def request():
            return client.messages.create(
                model=ANTHROPIC_MODEL,
                max_tokens=1600,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )

        message = _with_retries(request)
        raw = "".join(
            block.text for block in message.content
            if getattr(block, "type", None) == "text"
        )
    else:
        from openai import OpenAI

        client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            timeout=REQUEST_TIMEOUT_SECONDS,
        )

        def request():
            return client.chat.completions.create(
                model=OPENAI_MODEL,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )

        response = _with_retries(request)
        raw = response.choices[0].message.content or "{}"

    # Parsing is intentionally outside the retry block: malformed model output
    # is a validation failure, not a transient network failure.
    return json.loads(raw)
