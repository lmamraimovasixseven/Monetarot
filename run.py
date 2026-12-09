"""Cross-platform entry point: `python run.py` starts the dashboard.

Other tasks: `python run.py data|model|robust|report|facts|check|regression|test|all`, plus
`needs [YYYY-MM-DD ...]` (factor months a decision needs), `compare` (OLD vs NEW after a data update),
`forecast-log` (store the next-decision forecast before the decision) and `forecast-score` (score logged
forecasts once decisions are in the data). The Makefile only delegates here, so make is optional.
"""

from __future__ import annotations

import argparse
import os
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parent
APP = ROOT / "src" / "app.py"
DEFAULT_PORT = 8503
TASKS = {
    "data": [[sys.executable, "-m", "src.ingest"]],
    "model": [[sys.executable, "-m", "src.model"]],
    "robust": [[sys.executable, "-m", "src.robust_eval"]],
    "report": [[sys.executable, "-m", "src.compare"], [sys.executable, "-m", "src.report"],
               [sys.executable, "-m", "src.readme"]],
    "facts": [[sys.executable, "-m", "src.facts"], [sys.executable, "-m", "src.readme"]],
    "check": [[sys.executable, "-m", "src.check"]],
    "regression": [[sys.executable, "-m", "src.regression"]],
    "test": [[sys.executable, "-m", "pytest", "-q"]],
    "needs": [[sys.executable, "-m", "src.data_needs"]],
    "decision": [[sys.executable, "-m", "src.decision_rule"]],
    "desk": [[sys.executable, "-m", "src.forecast_desk", "desk"]],
    "site": [[sys.executable, "-m", "src.site_build"]],
    "patterns": [[sys.executable, "-m", "src.patterns"]],
    "corridor": [[sys.executable, "-m", "src.carry_corridor"]],
    "ovb": [[sys.executable, "-m", "src.ovb_check"]],  # D50: exploratory, writes model/extensions/, not the artifact
    "class-metrics": [[sys.executable, "-m", "src.class_metrics"]],  # D53: exploratory, writes model/extensions/
    "partners": [[sys.executable, "-m", "src.partner_context"]],  # D59: descriptive partner context, writes model/extensions/
    "traps": [[sys.executable, "-m", "src.traps"]],
    "forecast": [[sys.executable, "-m", "src.forecast_desk", "forecast"]],
    "model-card": [[sys.executable, "-m", "src.model_card"]],
    "prereg": [[sys.executable, "-m", "src.prereg"]],
    "prereg-check": [[sys.executable, "-m", "src.prereg", "check"]],
    "ledger": [[sys.executable, "-m", "src.data_doc"], [sys.executable, "-m", "src.ledger"]],
    "compare": [[sys.executable, "-m", "src.compare"]],
    "forecast-log": [[sys.executable, "-m", "src.forecast_log", "log"]],
    "forecast-score": [[sys.executable, "-m", "src.forecast_log", "score"]],
    "dashboard": [[sys.executable, "-m", "src.dashboard_view"]],
    "auto": [[sys.executable, "-m", "src.auto_forecast"]],  # D69: next forecast, scores and site; never fits
}
TASKS["defence"] = [[sys.executable, "-m", "src.defence_doc"],
                    [sys.executable, "-m", "src.defence_trace"]]  # D93: after the site, whose numbers it traces
TASKS["drill"] = [[sys.executable, "-m", "src.drill"]]
TASKS["trace"] = [[sys.executable, "-m", "src.trace"]]
TASKS["acceptance"] = [[sys.executable, "-m", "src.acceptance"]]
TASKS["root-docs"] = [[sys.executable, "-m", "src.root_docs"]]
TASKS["i18n-audit"] = [[sys.executable, "-m", "src.i18n_audit"]]  # D83: translation audit of site/ -> outputs/i18n_audit.md
# Одна команда (бриф, блок G): данные → проверки → модель → прогнозы → журнал → site/. Офлайн, из закоммиченных данных.
TASKS["update"] = (TASKS["data"] + TASKS["model"] + TASKS["robust"] + TASKS["report"] + TASKS["facts"] + TASKS["decision"]
                   + TASKS["prereg"] + TASKS["desk"] + TASKS["corridor"] + TASKS["ovb"] + TASKS["class-metrics"]
                   + TASKS["partners"] + TASKS["patterns"]
                   # model-card after dashboard: it reads the dashboard block's holdout scores (D53)
                   + TASKS["forecast-score"] + TASKS["dashboard"] + TASKS["model-card"] + TASKS["ledger"] + TASKS["site"]
                   + TASKS["defence"] + TASKS["root-docs"]
                   + TASKS["prereg-check"] + TASKS["traps"])
TASKS["all"] = TASKS["data"] + TASKS["model"] + TASKS["robust"] + TASKS["report"] + TASKS["facts"] + TASKS["test"]


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def _streamlit_command(port: int) -> list[str]:
    # Headless skips Streamlit's first-run e-mail prompt, which would block a fresh install.
    return [
        sys.executable, "-m", "streamlit", "run", str(APP),
        "--server.port", str(port),
        "--server.headless", "true",
        "--browser.gatherUsageStats", "false",
    ]


def _wait_for_health(port: int, process: subprocess.Popen, timeout: float) -> bool:
    deadline = time.monotonic() + timeout
    url = f"http://127.0.0.1:{port}/_stcore/health"
    while time.monotonic() < deadline:
        if process.poll() is not None:
            return False
        try:
            with urlopen(url, timeout=1) as response:
                if response.status == 200:
                    return True
        except (URLError, OSError):
            pass
        time.sleep(0.25)
    return False


def _stop(process: subprocess.Popen) -> None:
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def serve(port: int, open_browser: bool) -> int:
    process = subprocess.Popen(_streamlit_command(port), cwd=ROOT)
    try:
        if _wait_for_health(port, process, timeout=60):
            url = f"http://localhost:{port}"
            print(f"Dashboard running at {url} (Ctrl+C to stop)", flush=True)
            if open_browser:
                webbrowser.open(url)
        return process.wait()
    except KeyboardInterrupt:
        return 0
    finally:
        _stop(process)


def healthcheck(port: int | None) -> int:
    """Start the server, confirm it answers, render the page once, then stop."""
    port = port or _free_port()
    process = subprocess.Popen(
        _streamlit_command(port), cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        if not _wait_for_health(port, process, timeout=60):
            print(f"FAIL: server did not report healthy on port {port}")
            return 1
        with urlopen(f"http://127.0.0.1:{port}/", timeout=5) as response:
            page_ok = response.status == 200
        print(f"Server health: ok on port {port}; index page HTTP 200: {page_ok}")
    finally:
        _stop(process)

    from streamlit.testing.v1 import AppTest

    started = time.perf_counter()
    at = AppTest.from_file(str(APP)).run(timeout=60)
    elapsed = time.perf_counter() - started
    if at.exception or at.error or not at.title:
        print("FAIL: dashboard script did not render cleanly")
        for item in [*at.exception, *at.error]:
            print(f"  {item.value}")
        return 1
    print(f"Dashboard rendered: {at.title[0].value!r} in {elapsed:.2f} s")
    return 0 if page_ok else 1


def run_task(name: str, extra: list[str] | None = None) -> int:
    commands = [list(command) for command in TASKS[name]]
    if extra:
        commands[-1] += extra  # e.g. `python run.py needs 2026-12-04`
    for command in commands:
        print("+ " + " ".join(command[1:] if command[0] == sys.executable else command), flush=True)
        # Generated text contains characters such as "→" and "−" that a Windows console (cp1251) cannot encode.
        code = subprocess.call(command, cwd=ROOT, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        if code:
            return code
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     allow_abbrev=False)
    parser.add_argument("task", nargs="?", default="app", choices=["app", *TASKS])
    parser.add_argument("extra", nargs=argparse.REMAINDER,
                        help="arguments passed to the task in order (e.g. dates for `needs`, --series for `forecast`)")
    parser.add_argument("--port", type=int, default=None, help=f"dashboard port (default {DEFAULT_PORT})")
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser tab")
    parser.add_argument("--healthcheck", action="store_true",
                        help="start the server, verify it, render once, stop; exit code 0 on success")
    args = parser.parse_args(argv)
    if args.task != "app":
        return run_task(args.task, args.extra)
    if args.healthcheck:
        return healthcheck(args.port)
    return serve(args.port or DEFAULT_PORT, open_browser=not args.no_browser)


if __name__ == "__main__":
    sys.exit(main())
