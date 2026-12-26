import collections.abc
import contextlib
import socket
import subprocess
import time

from scripts.anki_connect_models import NoParams
from scripts.anki_connect_transport import ANKI_CONNECT_ADDRESS, post_to_anki_connect

_ANKI_COMMAND = "anki"
_ANKI_EXIT_TIMEOUT_SECONDS = 60
_ANKI_START_POLL_SECONDS = 1
_ANKI_START_TIMEOUT_SECONDS = 60


def _is_anki_connect_listening() -> bool:
    with socket.socket() as connection:
        return connection.connect_ex(ANKI_CONNECT_ADDRESS) == 0


def _wait_until_anki_connect_listens() -> None:
    deadline = time.monotonic() + _ANKI_START_TIMEOUT_SECONDS
    while not _is_anki_connect_listening():
        if time.monotonic() > deadline:
            raise TimeoutError("anki-connect-not-listening", ANKI_CONNECT_ADDRESS)
        time.sleep(_ANKI_START_POLL_SECONDS)


@contextlib.contextmanager
def keep_anki_app_open() -> collections.abc.Generator[None]:
    if _is_anki_connect_listening():
        yield
        return
    anki_process = subprocess.Popen(
        [_ANKI_COMMAND],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    _wait_until_anki_connect_listens()
    try:
        yield
    finally:
        post_to_anki_connect(action="guiExitAnki", params=NoParams())
        anki_process.wait(timeout=_ANKI_EXIT_TIMEOUT_SECONDS)
