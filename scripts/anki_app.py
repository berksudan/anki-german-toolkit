import collections.abc
import contextlib
import pathlib
import socket
import subprocess
import tempfile
import time

from scripts.anki_connect_models import NoParams
from scripts.anki_connect_transport import ANKI_CONNECT_ADDRESS, post_to_anki_connect
from scripts.anki_window import minimize_anki_main_window

_ANKI_COMMAND = "anki"
_ANKI_EXIT_TIMEOUT_SECONDS = 60
_ANKI_LOCK_PATH = pathlib.Path(tempfile.gettempdir()) / "anki-german-toolkit.lock"
_ANKI_START_POLL_SECONDS = 0.1
_ANKI_START_TIMEOUT_SECONDS = 60
_LOCK_HELD_EXIT_CODE = 1


def _is_anki_connect_listening() -> bool:
    with socket.socket() as connection:
        return connection.connect_ex(ANKI_CONNECT_ADDRESS) == 0


def _wait_until_anki_connect_listens() -> None:
    deadline = time.monotonic() + _ANKI_START_TIMEOUT_SECONDS
    while not _is_anki_connect_listening():
        if time.monotonic() > deadline:
            raise TimeoutError("anki-connect-not-listening", ANKI_CONNECT_ADDRESS)
        time.sleep(_ANKI_START_POLL_SECONDS)


def _is_anki_lock_held_after(*, timeout_seconds: int) -> bool:
    lock_attempt = subprocess.run(
        ["flock", "--timeout", str(timeout_seconds), _ANKI_LOCK_PATH, "true"],
        check=False,
    )
    return lock_attempt.returncode == _LOCK_HELD_EXIT_CODE


def start_anki_app_if_closed() -> bool:
    if _is_anki_connect_listening():
        return False
    subprocess.Popen(
        ["flock", "--nonblock", "--close", _ANKI_LOCK_PATH, _ANKI_COMMAND],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    _wait_until_anki_connect_listens()
    if _is_anki_lock_held_after(timeout_seconds=0):
        minimize_anki_main_window()
    return True


def close_anki_app_if_started_by_toolkit() -> bool:
    if not _is_anki_lock_held_after(timeout_seconds=0):
        return False
    post_to_anki_connect(action="guiExitAnki", params=NoParams())
    if _is_anki_lock_held_after(timeout_seconds=_ANKI_EXIT_TIMEOUT_SECONDS):
        raise TimeoutError("anki-app-not-closed", _ANKI_LOCK_PATH)
    return True


@contextlib.contextmanager
def keep_anki_app_open() -> collections.abc.Generator[None]:
    is_started_here = start_anki_app_if_closed()
    try:
        yield
    finally:
        if is_started_here:
            close_anki_app_if_started_by_toolkit()
