"""
Desktop shell for the Waves Method Book Toolkit.

Runs the Streamlit app as a subprocess on localhost, waits for it to be ready,
then wraps it in a frameless Pywebview window so the custom title-bar buttons
(min / restore / close) work as expected and Alt-key shortcuts are not
intercepted by a surrounding browser.

Usage:
    python webapp/desktop_launcher.py

Requires:  pywebview>=4.4   (see requirements.txt)
"""

from __future__ import annotations

import atexit
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

try:
    import webview  # pywebview
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "pywebview is not installed. Run: pip install pywebview>=4.4"
    ) from exc


HOST = "127.0.0.1"
PORT = int(os.environ.get("WAVES_STREAMLIT_PORT", "8601"))


class DesktopApi:
    """JS bridge.  Called from the browser as window.pywebview.api.<method>()."""

    def __init__(self) -> None:
        self._window: webview.Window | None = None
        self._maximized = False

    def bind(self, window: "webview.Window") -> None:
        self._window = window

    # --- Window controls --------------------------------------------------
    def minimize(self) -> None:
        if self._window is not None:
            self._window.minimize()

    def toggle_maximize(self) -> None:
        if self._window is None:
            return
        if self._maximized:
            self._window.restore()
        else:
            self._window.maximize()
        self._maximized = not self._maximized

    def close(self) -> None:
        if self._window is not None:
            self._window.destroy()

    # --- Environment probe ------------------------------------------------
    def is_desktop(self) -> bool:
        """JS calls this on load to detect the shell and enable native ops."""
        return True


def _port_open(host: str, port: int, timeout: float = 0.25) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def _wait_for_streamlit(host: str, port: int, max_wait: float = 45.0) -> bool:
    deadline = time.time() + max_wait
    while time.time() < deadline:
        if _port_open(host, port):
            return True
        time.sleep(0.25)
    return False


def _start_streamlit(app_file: Path) -> subprocess.Popen:
    cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(app_file),
        "--server.headless=true",
        f"--server.port={PORT}",
        "--server.address=127.0.0.1",
        "--server.runOnSave=false",
        "--browser.gatherUsageStats=false",
    ]
    # stdout/stderr to DEVNULL to keep the desktop launcher terminal clean.
    # If you need to debug Streamlit itself, swap DEVNULL for subprocess.PIPE
    # and log the output.
    return subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def main() -> int:
    here = Path(__file__).resolve().parent
    app_file = here / "streamlit_app.py"
    if not app_file.exists():
        print(f"streamlit_app.py not found at {app_file}", file=sys.stderr)
        return 2

    if _port_open(HOST, PORT):
        print(
            f"Port {PORT} is already in use. Assuming an existing Streamlit "
            f"server and attaching to it.",
            file=sys.stderr,
        )
        proc: subprocess.Popen | None = None
    else:
        proc = _start_streamlit(app_file)
        atexit.register(
            lambda: proc.kill() if proc and proc.poll() is None else None
        )
        if not _wait_for_streamlit(HOST, PORT):
            print("Streamlit did not start in time.", file=sys.stderr)
            if proc.poll() is None:
                proc.kill()
            return 1

    api = DesktopApi()
    window = webview.create_window(
        title="Waves Method Book Toolkit",
        url=f"http://{HOST}:{PORT}/",
        js_api=api,
        width=1500,
        height=950,
        min_size=(1024, 640),
        frameless=True,       # we render our own Excel-style title bar
        easy_drag=False,      # drag handled by CSS -webkit-app-region
    )
    api.bind(window)

    # Kick off the native event loop. webview.start() blocks until the
    # window is closed.
    webview.start()

    # Graceful shutdown of the child Streamlit process.
    if proc is not None and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
    return 0


if __name__ == "__main__":
    sys.exit(main())
