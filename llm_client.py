"""One way to call any provider, with every attempt counted and logged.

List the models your key can use (does not generate text):
    python llm_client.py models groq
"""
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parent
CALL_LOG = ROOT / "logs" / "llm_calls.jsonl"
HARD_CAP = 150  # Tier A cap in the brief; retries and tests count too

# Seconds between calls. Groq allows 10 requests and 8,000 tokens a minute on gpt-oss-120b.
MIN_GAP_S = {"groq": 10, "gemini": 4}

# All three providers accept the same OpenAI-style request.
PROVIDERS = {
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai/", "GEMINI_API_KEY"),
    "groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY"),
    "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY"),
}


def has_key(provider):
    load_dotenv(ROOT / ".env")
    return bool(os.getenv(PROVIDERS[provider][1], "").strip())


def make_client(provider):
    base_url, key_name = PROVIDERS[provider]
    if not has_key(provider):
        raise RuntimeError(f"{key_name} is empty. Add it to .env")
    # max_retries=0: the library would otherwise retry silently and spoil the count.
    return OpenAI(base_url=base_url, api_key=os.environ[key_name].strip(), max_retries=0, timeout=60)


def calls_used(log=None):
    log = Path(log or CALL_LOG)
    if not log.exists():
        return 0
    with log.open(encoding="utf-8") as f:
        return sum(json.loads(line)["event"] == "attempt" for line in f if line.strip())


def saved(provider, model, prompt, log=None):
    """Return the logged response to this exact request, or None. Costs no call."""
    log = Path(log or CALL_LOG)
    if not log.exists():
        return None
    with log.open(encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    asked = {r["call"] for r in rows if r["event"] == "attempt"
             and (r["provider"], r["model"], r["prompt"]) == (provider, model, prompt)}
    return next((r for r in rows if r["event"] == "response" and r["call"] in asked), None)


def _pace(provider, log):
    """Wait until MIN_GAP_S has passed since the last attempt with this provider."""
    if not MIN_GAP_S.get(provider) or not log.exists():
        return
    with log.open(encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    times = [r["time"] for r in rows if r["event"] == "attempt" and r["provider"] == provider]
    if times:
        since = (datetime.now(timezone.utc) - datetime.fromisoformat(times[-1])).total_seconds()
        time.sleep(max(0, MIN_GAP_S[provider] - since))


def _write(log, row):
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def ask(provider, model, prompt, purpose, temperature=0, log=None, client=None):
    """Make exactly one call. Returns the raw text. Raises if the call fails.

    The attempt is logged before sending, so failed calls and crashes still count.
    """
    log = Path(log or CALL_LOG)
    number = calls_used(log) + 1
    if number > HARD_CAP:
        raise RuntimeError(f"Call budget of {HARD_CAP} is used up")
    client = client or make_client(provider)
    _pace(provider, log)
    base = {"call": number, "provider": provider, "model": model, "purpose": purpose}
    _write(log, {"event": "attempt", **base, "time": datetime.now(timezone.utc).isoformat(), "prompt": prompt})
    start = time.perf_counter()
    try:
        r = client.chat.completions.create(
            model=model, temperature=temperature, messages=[{"role": "user", "content": prompt}]
        )
    except Exception as e:
        _write(log, {"event": "error", **base, "latency_s": round(time.perf_counter() - start, 3),
                     "error": f"{type(e).__name__}: {e}"[:500]})
        raise
    text = r.choices[0].message.content or ""
    _write(log, {"event": "response", **base, "latency_s": round(time.perf_counter() - start, 3),
                 "input_tokens": getattr(r.usage, "prompt_tokens", None),
                 "output_tokens": getattr(r.usage, "completion_tokens", None),
                 "finish_reason": r.choices[0].finish_reason, "response": text})
    return text


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "models" or sys.argv[2] not in PROVIDERS:
        sys.exit(f"Usage: python llm_client.py models [{'|'.join(PROVIDERS)}]")
    try:
        print("\n".join(sorted(m.id for m in make_client(sys.argv[2]).models.list())))
    except RuntimeError as e:
        sys.exit(str(e))
