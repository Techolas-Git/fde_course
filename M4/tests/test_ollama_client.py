import socket
import threading

import pytest

from llm import BadRequest, LLMError, Message
from llm.ollama import OllamaClient
from tools.mock_ollama import serve


@pytest.fixture(scope="module")
def host():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    srv = serve(port)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{port}"
    srv.shutdown()


def test_chat_and_usage(host):
    r = OllamaClient(host=host).chat([Message("user", "hi")])
    assert r.provider == "ollama" and r.input_tokens == 42 and r.text


def test_chat_json_sends_the_schema_as_format(host):
    from structured import Triage
    r = OllamaClient(host=host).chat_json([Message("user", "where is NK-1042")], Triage.model_json_schema())
    assert Triage.model_validate_json(r.text).order_id == "NK-1042"


def test_stream_collects_text(host):
    pieces = list(OllamaClient(host=host).stream([Message("user", "hi")]))
    assert "".join(pieces).startswith("Namaskaram")


def test_missing_model_and_server_down(host):
    with pytest.raises(BadRequest):
        OllamaClient(model="nope:1b", host=host).chat([Message("user", "hi")])
    with pytest.raises(LLMError):
        OllamaClient(host="http://127.0.0.1:9").chat([Message("user", "hi")])
