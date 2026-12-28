import ctypes
import subprocess
import time

_ANKI_MAIN_WINDOW_MARKER = ' - Anki": ("anki" "Anki")'
_DEFAULT_SCREEN_NUMBER = 0
_SHOWN_STATE_MARKER = "window state"
_WINDOW_SETTLE_SECONDS = 1
_WINDOW_SHOWN_POLL_SECONDS = 0.1
_WINDOW_SHOWN_TIMEOUT_SECONDS = 30
_X11_LIBRARY = "libX11.so.6"


def _find_anki_main_window_id() -> str | None:
    window_tree = subprocess.run(
        ["xwininfo", "-root", "-tree"], check=True, capture_output=True, text=True
    ).stdout
    for window_line in window_tree.splitlines():
        if _ANKI_MAIN_WINDOW_MARKER in window_line:
            return window_line.split()[0]
    return None


def _is_window_shown(*, window_id: str) -> bool:
    window_state = subprocess.run(
        ["xprop", "-id", window_id, "WM_STATE"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return _SHOWN_STATE_MARKER in window_state


def _wait_until_anki_main_window_is_shown() -> str:
    deadline = time.monotonic() + _WINDOW_SHOWN_TIMEOUT_SECONDS
    while time.monotonic() < deadline:
        window_id = _find_anki_main_window_id()
        if window_id is not None and _is_window_shown(window_id=window_id):
            return window_id
        time.sleep(_WINDOW_SHOWN_POLL_SECONDS)
    raise TimeoutError("anki-main-window-not-shown")


def _request_window_minimize(*, window_id: str) -> None:
    x11 = ctypes.CDLL(_X11_LIBRARY)
    x11.XOpenDisplay.restype = ctypes.c_void_p
    x11.XIconifyWindow.argtypes = (ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int)
    x11.XCloseDisplay.argtypes = (ctypes.c_void_p,)
    display = x11.XOpenDisplay(None)
    x11.XIconifyWindow(display, int(window_id, 16), _DEFAULT_SCREEN_NUMBER)
    x11.XCloseDisplay(display)


def minimize_anki_main_window() -> None:
    window_id = _wait_until_anki_main_window_is_shown()
    time.sleep(_WINDOW_SETTLE_SECONDS)
    _request_window_minimize(window_id=window_id)
