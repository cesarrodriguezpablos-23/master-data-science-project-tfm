"""Privacy-preserving LLM usage and cost estimation."""

import math
import os

from src.recruitment.prompts import (
    get_prompt_metadata,
)


MODEL_RATE_PREFIXES = {
    "gemini-3.5-flash": "GEMINI_FLASH",
    "gemini-3.5-flash-lite": "GEMINI_FLASH_LITE",
}


def safe_token_count(value):
    """Accept only non-negative integer token counts."""

    if type(value) is int and value >= 0:
        return value

    return None


def read_rate(name):
    """Read an explicitly configured USD rate per million tokens."""

    try:
        value = float(os.getenv(name, ""))
    except (TypeError, ValueError):
        return None

    if not math.isfinite(value) or value < 0:
        return None

    return value


def estimate_cost_usd(
    model,
    input_tokens,
    output_tokens,
    thinking_tokens,
    cached_tokens,
):
    """Estimate token charges using configured rates."""

    prefix = MODEL_RATE_PREFIXES.get(model)

    if prefix is None:
        return None

    counts = (
        input_tokens,
        output_tokens,
        thinking_tokens,
        cached_tokens,
    )

    if any(
        safe_token_count(value) is None
        for value in counts
    ):
        return None

    if cached_tokens > input_tokens:
        return None

    input_rate = read_rate(
        f"{prefix}_INPUT_USD_PER_MILLION"
    )

    output_rate = read_rate(
        f"{prefix}_OUTPUT_USD_PER_MILLION"
    )

    if input_rate is None or output_rate is None:
        return None

    cached_rate = 0.0

    if cached_tokens:
        cached_rate = read_rate(
            f"{prefix}_CACHED_USD_PER_MILLION"
        )

        if cached_rate is None:
            return None

    try:
        cost = (
            (input_tokens - cached_tokens) * input_rate
            + cached_tokens * cached_rate
            + (output_tokens + thinking_tokens) * output_rate
        ) / 1_000_000

    except OverflowError:
        return None

    if not math.isfinite(cost):
        return None

    return round(cost, 10)


def extract_usage(response, model):
    """Extract numerical metadata without retaining response content."""

    usage = getattr(response, "usage_metadata", None)

    fields = {
        "input_tokens": "prompt_token_count",
        "output_tokens": "candidates_token_count",
        "thinking_tokens": "thoughts_token_count",
        "cached_tokens": "cached_content_token_count",
        "total_tokens": "total_token_count",
    }

    result = {
        name: safe_token_count(
            getattr(usage, attribute, None)
        )
        for name, attribute in fields.items()
    }

    result["usage_available"] = any(
        value is not None
        for value in result.values()
    )

    result["estimated_cost_usd"] = estimate_cost_usd(
        model,
        result["input_tokens"],
        result["output_tokens"],
        result["thinking_tokens"],
        result["cached_tokens"],
    )

    return result


def build_prompt_trace(operation):
    """Return registered base-prompt metadata only."""

    try:
        metadata = get_prompt_metadata(operation)
    except KeyError:
        return {
            "prompt_version": None,
            "base_prompt_sha256": None,
        }

    return {
        "prompt_version": metadata["version"],
        "base_prompt_sha256": metadata["sha256"],
    }
