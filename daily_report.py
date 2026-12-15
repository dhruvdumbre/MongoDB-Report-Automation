import argparse
import logging
import sys
from datetime import date, datetime, timedelta

import config
from queries import REPORTS, run_report
from report import parse_date, save_csv

logger = logging.getLogger("daily_report")


def main():
    parser = argparse.ArgumentParser(description="Run the daily reports.")
    parser.add_argument("--date", type=parse_date,
                        help="Day to report on (default: yesterday)")
    args = parser.parse_args()

    config.setup_logging(config.LOG_DIR / "daily_report.log")

    day = args.date or (date.today() - timedelta(days=1))   # default = yesterday
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")        # e.g. 20261128_070001
    logger.info("=== Daily run started for %s ===", day)

    failures = 0
    for name in REPORTS:
        try:
            df = run_report(name, day, day)                 # from = to = that day
            path = save_csv(df, f"{name}_{day}_{stamp}.csv")
            logger.info("SUCCESS | %s | %d rows | %s", name, len(df), path.name)
        except Exception:
            # We catch everything on purpose: one broken report
            # should not stop the others. The error is logged in full.
            failures += 1
            logger.exception("FAILURE | %s", name)

    logger.info("=== Daily run finished: %d failed ===", failures)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())