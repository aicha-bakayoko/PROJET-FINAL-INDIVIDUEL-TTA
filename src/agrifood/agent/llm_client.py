"""OpenRouter (OpenAI-compatible) chat-completion client for the briefing agent.

Free OpenRouter models have unreliable function/tool-calling support, so this
client does NOT do live tool-calling: it receives a fully precomputed data
pack (built from Calculator methods, each already carrying a citation) and
asks the model only to narrate it in prose, under a strict system prompt
that forbids introducing any number not present in the pack.
"""
from __future__ import annotations

import logging

from agrifood.config import get_llm_config

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a food-security analyst writing a short briefing memo about African agricultural markets.
You will be given a DATA PACK (already-computed figures) and a CITATION LEDGER (exact source tags).
Rules you MUST follow:
1. Only use numbers that appear in the DATA PACK. Never invent, estimate, or round a number that is not present there.
2. After every number you state, append its citation tag exactly as given in the ledger, e.g. [source: FAOSTAT QCL, Production, t, Nigeria, Maize, 2004-2023].
3. Describe forecasts as projections, never as certain outcomes, and mention they carry a margin of error.
4. If a shock scenario is included, describe it explicitly as a hypothetical illustration, not a real event or a prediction of the future.
5. If a figure is missing or unavailable, say so plainly rather than guessing or omitting it silently.
6. Write concise business prose organized under these headings: Key Figures, Growth & Trend, Anomalies & Structural Breaks, Production vs Trade, Forecast, Scenario (only if provided), Sources.
7. Format with Markdown: the memo title as a single "# " heading on its own line, and each section name from rule 6 as a "## " heading on its own line. Use "- " for bullet points. Do not use any other Markdown syntax (no bold, no tables).
8. Output ONLY the final memo text. Do not show reasoning, planning, chain-of-thought, or any internal deliberation about how to follow these rules - if you are a reasoning model, keep all of that out of your response entirely. The first character of your reply must be "# ".
"""


class NoAPIKeyConfigured(RuntimeError):
    pass


class LLMUnavailableError(RuntimeError):
    pass


def generate_memo_text(data_pack_text: str) -> str:
    cfg = get_llm_config()
    if not cfg.enabled:
        raise NoAPIKeyConfigured("OPENROUTER_API_KEY is not set")

    from openai import OpenAI
    client = OpenAI(base_url=cfg.base_url, api_key=cfg.api_key)

    last_error: Exception | None = None
    for model_id in cfg.model_candidates:
        try:
            resp = client.chat.completions.create(
                model=model_id,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": data_pack_text},
                ],
                temperature=cfg.temperature,
                max_tokens=cfg.max_tokens,
            )
            content = resp.choices[0].message.content
            if content:
                return content
            last_error = RuntimeError(f"Empty response from {model_id}")
        except Exception as exc:
            logger.warning("OpenRouter model %r failed (%s); trying next candidate.", model_id, exc)
            last_error = exc
            continue
    raise LLMUnavailableError(f"{_classify_error(last_error)} ({last_error})")


def _classify_error(error: Exception | None) -> str:
    """Turn the last per-candidate exception into a short, user-facing reason."""
    from openai import APIConnectionError, APIStatusError, AuthenticationError, RateLimitError

    if isinstance(error, AuthenticationError):
        return "OpenRouter rejected the API key (invalid or revoked)"
    if isinstance(error, RateLimitError):
        return "OpenRouter rate limit reached on every candidate model"
    if isinstance(error, APIConnectionError):
        return "Could not reach OpenRouter (network error)"
    if isinstance(error, APIStatusError):
        return f"OpenRouter returned an error (HTTP {error.status_code})"
    return "All OpenRouter model candidates failed"
