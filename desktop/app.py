"""Tanzir AI Studio — entry point.

Publisher: Tanzir Ahmed.

Usage:
    python app.py            # open the desktop window
    python app.py --serve    # print the local URL and serve without a window
    python app.py --browser  # serve and open the UI in the default browser
"""

from __future__ import annotations

import argparse
import os
import sys
import threading
import webbrowser
from pathlib import Path

from studio import APP_NAME, APP_VERSION, PUBLISHER
from studio.server import serve


def storage_path() -> str:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home() / ".cache")
    path = Path(base) / "TanzirAIStudio"
    path.mkdir(parents=True, exist_ok=True)
    return str(path)


def run_blocking(server) -> int:
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=f"{APP_NAME} by {PUBLISHER}")
    parser.add_argument("--serve", action="store_true", help="run the local server only")
    parser.add_argument("--browser", action="store_true", help="open the UI in the default browser")
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {APP_VERSION}")
    args = parser.parse_args(argv)

    server, url, _token = serve()

    if args.serve:
        print(f"STUDIO_URL={url}", flush=True)
        return run_blocking(server)

    if args.browser:
        threading.Thread(target=server.serve_forever, name="studio-http", daemon=True).start()
        webbrowser.open(url)
        print(f"STUDIO_URL={url}", flush=True)
        try:
            while True:
                threading.Event().wait(0.5)
        except KeyboardInterrupt:
            server.shutdown()
            server.server_close()
        return 0

    try:
        import webview
    except ImportError:
        print("pywebview is not installed; opening the UI in the default browser instead.")
        threading.Thread(target=server.serve_forever, name="studio-http", daemon=True).start()
        webbrowser.open(url)
        print(f"STUDIO_URL={url}", flush=True)
        try:
            while True:
                threading.Event().wait(0.5)
        except KeyboardInterrupt:
            server.shutdown()
            server.server_close()
        return 0

    threading.Thread(target=server.serve_forever, name="studio-http", daemon=True).start()

    window = webview.create_window(
        f"{APP_NAME} — {PUBLISHER}",
        url=url,
        width=1320,
        height=880,
        min_size=(980, 660),
        background_color="#0a0618",
        text_select=True,
    )

    def on_closed() -> None:
        server.shutdown()
        server.server_close()

    window.events.closed += on_closed

    webview.start(storage_path=storage_path(), private_mode=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
