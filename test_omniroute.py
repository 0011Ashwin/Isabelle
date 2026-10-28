import os
from anthropic import Anthropic


# clean-env 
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

# get client function connect the Omniroute server with the Anthropic client. It reads the base URL and API key from environment variables, ensuring they are set and cleaned of any extraneous whitespace or quotes. If either the base URL or API key is missing, it raises a RuntimeError. The function returns an instance of the Anthropic client configured with the provided base URL and API key.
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

# extract the text from the response object returned by the Anthropic client. It iterates through the content blocks of the response, checking for blocks of type "text". When it finds such blocks, it appends their text content to a list. Finally, it joins all the collected text parts into a single string, separated by newlines, and returns this string. This function effectively filters out any non-text content, such as thinking blocks, from the response.
def extract_text(response):
    """Extract normal text blocks while ignoring thinking blocks."""
    text_parts = []

    for block in response.content:
        if getattr(block, "type", None) == "text":
            text_parts.append(block.text)

    return "\n".join(text_parts)

# get model function retrieves the model name from the environment variable "ANTHROPIC_MODEL". If this variable is not set, it defaults to "auto/claude-opus". The function returns the cleaned model name, ensuring that any extraneous whitespace or quotes are removed.
def main():
    client = get_client()

    model = _clean_env(
        "ANTHROPIC_MODEL",
        "auto/claude-opus",
    )

    print(f"Testing OmniRoute...")
    print(f"Endpoint: {_clean_env('ANTHROPIC_BASE_URL')}")
    print(f"Model: {model}")
    # client message created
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

# Entry point for the script.
if __name__ == "__main__":
    main()