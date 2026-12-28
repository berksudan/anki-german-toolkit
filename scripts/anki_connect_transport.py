import json
import time
import urllib.request

import pydantic

from scripts.anki_connect_models import (
    AnkiConnectReply,
    RpcErrorDetails,
    RpcReply,
)

_ANKI_BUSY_ERROR = RpcErrorDetails(type="busy")
_ANKI_BUSY_POLL_SECONDS = 0.5
_ANKI_BUSY_TIMEOUT_SECONDS = 60
_ANKI_CONNECT_HOST = "127.0.0.1"
_ANKI_CONNECT_PORT = 8765
_ANKI_CONNECT_URL = f"http://{_ANKI_CONNECT_HOST}:{_ANKI_CONNECT_PORT}"
_ANKI_CONNECT_RPC_URL = _ANKI_CONNECT_URL + "/api/v1"
_ANKI_CONNECT_VERSION = 6

ANKI_CONNECT_ADDRESS = (_ANKI_CONNECT_HOST, _ANKI_CONNECT_PORT)


def _post_json(*, url: str, request_body: str) -> bytes:
    request = urllib.request.Request(url, data=request_body.encode(), method="POST")
    with urllib.request.urlopen(request) as response:
        return response.read()


def post_to_anki_connect(*, action: str, params: pydantic.BaseModel) -> bytes:
    request_body = json.dumps(
        {
            "action": action,
            "version": _ANKI_CONNECT_VERSION,
            "params": params.model_dump(),
        }
    )
    response_body = _post_json(url=_ANKI_CONNECT_URL, request_body=request_body)
    error = AnkiConnectReply.model_validate_json(response_body).error
    if error is not None:
        raise RuntimeError("anki-connect-request-failed", error, request_body)
    return response_body


def call_anki_connect_rpc(*, method: str, params: pydantic.BaseModel) -> bytes:
    request_body = json.dumps(
        {"jsonrpc": "2.0", "id": 1, "method": method, "params": params.model_dump()}
    )
    deadline = time.monotonic() + _ANKI_BUSY_TIMEOUT_SECONDS
    while True:
        response_body = _post_json(url=_ANKI_CONNECT_RPC_URL, request_body=request_body)
        error = RpcReply.model_validate_json(response_body).error
        if error is None:
            return response_body
        if error.data != _ANKI_BUSY_ERROR or time.monotonic() > deadline:
            raise RuntimeError("anki-connect-rpc-failed", error.message, request_body)
        time.sleep(_ANKI_BUSY_POLL_SECONDS)
