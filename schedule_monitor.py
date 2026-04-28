#!/usr/bin/env python3
"""
Scheduler for the GNCC Media Monitor.

Runs the monitor automatically on a biweekly or monthly cadence using the
`schedule` library.  Intended to be kept alive as a long-running process
(e.g. via systemd, screen, or a Docker container).

Usage
-----
  python schedule_monitor.py                 # uses REPORT_FREQUENCY env var
  python schedule_monitor.py --frequency monthly
  python schedule_monitor.py --demo          # offline demo mode

The scheduler also supports a --run-now flag to fire the pipeline immediately
on startup (useful for verifying configuration before the first scheduled run).
"""

from __future__ import annotations

import argparse
import logging
import subprocess
import sys
import time
from pathlib import Path

import schedule

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("gncc_scheduler")

SCRIPT = Path(__file__).parent / "run_monitor.py"


def _run_monitor(demo: bool = False) -> None:
    """Invoke run_monitor.py as a subprocess so each run gets a clean slate."""
    cmd = [sys.executable, str(SCRIPT)]
    if demo:
        cmd.append("--demo")
    logger.info("Starting media monitor run: %s", " ".join(cmd))
    result = subprocess.run(cmd, capture_output=False)
    if result.returncode != 0:
        logger.error("Monitor run exited with code %d", result.returncode)
    else:
        logger.info("Monitor run completed successfully.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scheduled runner for the GNCC Media Monitor."
    )
    parser.add_argument(
        "--frequency", choices=["biweekly", "monthly"],
        default=None,
        help="Override REPORT_FREQUENCY env var.",
    )
    parser.add_argument(
        "--run-now", action="store_true",
        help="Execute the pipeline immediately on startup.",
    )
    parser.add_argument(
        "--demo", action="store_true",
        help="Pass --demo to run_monitor.py (no API calls).",
    )
    args = parser.parse_args()

    import os
    frequency = args.frequency or os.getenv("REPORT_FREQUENCY", "biweekly")

    def job():
        _run_monitor(demo=args.demo)

    # Schedule the job
    if frequency == "monthly":
        # Run on the 1st of every month at 06:00
        schedule.every().month.do(job)
        logger.info("Scheduled: monthly on the 1st at 06:00")
    else:
        # Run every 14 days at 06:00 (Monday of alternating weeks acts as proxy)
        schedule.every(14).days.at("06:00").do(job)
        logger.info("Scheduled: every 14 days at 06:00")

    if args.run_now:
        logger.info("--run-now flag set — executing immediately.")
        job()

    logger.info("Scheduler active. Press Ctrl+C to stop.")
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("Scheduler stopped.")


if __name__ == "__main__":
    main()
