"""Thin wrapper around the Claude API.

`structured()` uses the API's structured outputs: we pass a Pydantic model,
the API constrains Claude's answer to that model's JSON schema, and the SDK
hands back a validated instance of the model.
"""
import os
from typing import Type, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def _load_dotenv():
    """Read KEY=value lines from .env in the project root (no extra package needed)."""
    from pathlib import Path
    env = Path(__file__).resolve().parent.parent / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv()

DEFAULT_MODEL = os.environ.get("DEALDESK_MODEL", "claude-sonnet-5-5")
_client = None


def client():
    global _client
    if _client is None:
        import anthropic  # imported lazily so the rules baseline works without the package/key
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise RuntimeError("Set ANTHROPIC_API_KEY (see .env.example) or use the rules backend.")
        _client = anthropic.Anthropic()
    return _client


def structured(system: str, user: str, model_cls: Type[T], model: str = None,
               max_tokens: int = 16000) -> T:
    # max_tokens is only a ceiling; it is high because the model's thinking counts toward it.
    resp = client().messages.parse(
        model=model or DEFAULT_MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
        output_format=model_cls,
    )
    if resp.parsed_output is None:  # e.g. the model refused or ran out of tokens
        raise RuntimeError(f"Claude returned no structured output (stop_reason={resp.stop_reason}).")
    return resp.parsed_output


def text(system: str, user: str, model: str = None, max_tokens: int = 16000) -> str:
    # Reply length is set by the prompt ("under 140 words"); max_tokens is only a ceiling
    # and must leave room for the model's thinking, which counts toward it.
    resp = client().messages.create(
        model=model or DEFAULT_MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    if resp.stop_reason == "max_tokens":  # never show a draft that stops mid-sentence
        raise RuntimeError("Claude's reply was cut off by max_tokens.")
    return "".join(b.text for b in resp.content if b.type == "text").strip()
