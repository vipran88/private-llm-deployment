"""Minimal Python client example for the streaming chat endpoint."""

import os

import httpx

API_URL = os.environ.get("API_URL", "http://localhost:8000")
API_KEY = os.environ.get("API_KEY", "change-me")


def main() -> None:
    payload = {
        "messages": [
            {"role": "user", "content": "Explain Docker in two sentences."}
        ],
        "stream": True,
    }
    headers = {"X-API-Key": API_KEY}

    with httpx.Client(timeout=120.0) as client:
        with client.stream(
            "POST", f"{API_URL}/v1/chat", json=payload, headers=headers
        ) as response:
            response.raise_for_status()
            for chunk in response.iter_text():
                print(chunk, end="", flush=True)
    print()


if __name__ == "__main__":
    main()
