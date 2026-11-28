"""Launch the AgentQuant dashboard in a native desktop window.

Starts the Streamlit app on a free local port, waits until it is healthy,
opens it in a pywebview window, and stops the server when the window closes.

    python desktop_app.py
"""
from __future__ import annotations

import atexit
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APP = ROOT / "app" / "streamlit_app.py"
TITLE = "AgentQuant"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_healthy(url: str, proc: subprocess.Popen, timeout: float = 90.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if proc.poll() is not None:
            raise SystemExit(f"Streamlit exited early with code {proc.returncode}")
        try:
            with urllib.request.urlopen(f"{url}/_stcore/health", timeout=1) as r:
                if r.status == 200:
                    return
        except OSError:
            time.sleep(0.4)
    raise SystemExit("Streamlit did not become healthy in time")


def main() -> int:
    try:
        import webview
    except ImportError:
        print('pywebview is missing. Run: python -m pip install pywebview')
        return 1

    port = free_port()
    env = {**os.environ, "PYTHONPATH": str(ROOT), "STREAMLIT_BROWSER_GATHER_USAGE_STATS": "false"}
    proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", str(APP),
         "--server.port", str(port), "--server.address", "127.0.0.1",
         "--server.headless", "true", "--browser.gatherUsageStats", "false"],
        cwd=ROOT, env=env, start_new_session=True,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    def stop(*_: object) -> None:
        if proc.poll() is None:
            try:
                os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass

    atexit.register(stop)
    url = f"http://127.0.0.1:{port}"
    wait_healthy(url, proc)
    webview.create_window(TITLE, url, width=1440, height=900, min_size=(1000, 650))
    webview.start()
    stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
