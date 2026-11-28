import asyncio
import json

from harness_py.llm import LLMConfig, OpenAICompatibleClient


class FakeResponse:
    def __init__(self, lines):
        self.lines = [line.encode() if isinstance(line, str) else line for line in lines]
        self.closed = False

    def __iter__(self):
        return iter(self.lines)

    def close(self):
        self.closed = True


def test_stream_chat_parses_sse_and_sends_auth():
    captured = {}

    def opener(request, timeout):
        captured["url"] = request.full_url
        captured["headers"] = dict(request.headers)
        captured["body"] = json.loads(request.data)
        captured["timeout"] = timeout
        return FakeResponse(
            [
                b"event: message\n",
                b'data: {"choices":[{"delta":{"content":"hel"},"finish_reason":null}]}\n',
                b'data: {"choices":[{"delta":{"content":"lo"},"finish_reason":"stop"}]}\n',
                b"data: [DONE]\n",
            ]
        )

    async def scenario():
        client = OpenAICompatibleClient(
            LLMConfig("https://api.example/v1", "sk-secret", "model", 3), opener=opener
        )
        return [delta async for delta in client.stream_chat([{"role": "user", "content": "hi"}])]

    deltas = asyncio.run(scenario())
    assert "Bearer sk-secret" in captured["headers"]["Authorization"]
    assert captured["body"]["stream"] is True
    assert "".join(delta.text for delta in deltas) == "hello"
    assert deltas[-1].finish_reason == "stop"


def test_client_handles_http_error():
    class FakeHTTPError(Exception):
        code = 429

        def read(self):
            return b"rate limited"

    def opener(request, timeout):
        raise FakeHTTPError()

    # urllib HTTPError is normally caught; this test verifies arbitrary failures are not masked.
    async def scenario():
        client = OpenAICompatibleClient(LLMConfig("http://x", "", "m"), opener=opener)
        return [delta async for delta in client.stream_chat([])]

    try:
        asyncio.run(scenario())
    except FakeHTTPError:
        pass
    else:
        raise AssertionError("unexpected opener error should not be silently swallowed")
