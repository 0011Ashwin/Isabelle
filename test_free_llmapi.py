"""Test the OpenAI-compatible connection to the local FreeLLMAPI server."""
import os
from openai import OpenAI

from dotenv import load_dotenv
load_dotenv()


def _clean_env(name, default=None):
    value = os.environ.get(name, default)
    if value is None:
        return None
    cleaned = str(value).strip()
    if len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in {'"', "'"}:
        cleaned = cleaned[1:-1].strip()
    return cleaned


def main():
    base_url = _clean_env("Free_LLM_BASE_URL") or _clean_env("ANTHROPIC_BASE_URL")
    base_url = base_url.rstrip("/")
    if not base_url.endswith(("/v1", "/v2")):
        base_url += "/v1"
    api_key = _clean_env("Free_LLM_API_KEY") or _clean_env("ANTHROPIC_API_KEY")
    model = _clean_env("Free_LLM_MODEL") or _clean_env("ANTHROPIC_MODEL", "auto")

    if not base_url:
        raise RuntimeError("ANTHROPIC_BASE_URL is not set.")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set.")

    print("Testing FreeLLMAPI connection...")
    print(f"  Endpoint : {base_url}")
    print(f"  Model    : {model}")

    client = OpenAI(base_url=base_url, api_key=api_key, timeout=30)

    try:
        response = client.chat.completions.create(
            model=model,
            max_tokens=100,
            messages=[
                {"role": "user", "content": "Say exactly: FreeLLMAPI connection works."},
            ],
        )
        text = response.choices[0].message.content
        print("\n=== RESPONSE ===")
        print(text)
        print("================")
    except Exception as e:
        raise RuntimeError(f"FreeLLMAPI request failed: {e}") from e


if __name__ == "__main__":
    main()
