import os
from anthropic import Anthropic


def _clean_env(name, default=None):
    value = os.environ.get(name, default)
    if value is None:
        return None
    cleaned = str(value).strip()
    if (
        len(cleaned) >= 2
        and cleaned[0] == cleaned[-1]
        and cleaned[0] in {'"', "'"}
    ):
        cleaned = cleaned[1:-1].strip()
    return cleaned


def get_client():
    """Create an Anthropic-compatible client connected to OmniRoute."""
    base_url = _clean_env("ANTHROPIC_BASE_URL")
    api_key = _clean_env("ANTHROPIC_API_KEY")

    if not base_url:
        raise RuntimeError("ANTHROPIC_BASE_URL is not set.")

    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set.")

    return Anthropic(
        base_url=base_url,
        api_key=api_key,
    )


def extract_text(response):
    """Extract normal text blocks while ignoring thinking blocks."""
    text_parts = []

    for block in response.content:
        if getattr(block, "type", None) == "text":
            text_parts.append(block.text)

    return "\n".join(text_parts)


def main():
    client = get_client()

    model = _clean_env(
        "ANTHROPIC_MODEL",
        "auto/best-free",
    )

    print(f"Testing OmniRoute...")
    print(f"Endpoint: {_clean_env('ANTHROPIC_BASE_URL')}")
    print(f"Model: {model}")

    response = client.messages.create(
        model=model,
        max_tokens=200,
        messages=[
            {
                "role": "user",
                "content": "Say exactly: OmniRoute Python connection works.",
            }
        ],
    )

    print("\n=== RESPONSE ===")
    print(extract_text(response))
    print("================")


if __name__ == "__main__":
    main()