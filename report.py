# command line tool
import argparse
import logging
import sys
from datetime import datetime

import config
from queries import REPORTS, run_report

logger = logging.getLogger(__name__)

def parse_date(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a valid date. Use YYYY-MM-DD.")

def save_csv(df, filename):
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = config.OUTPUT_DIR / filename
    df.to_csv(path, index=False)
    return path

def main():
    parser = argparse.ArgumentParser(description="Run a predefined MongoDB report.")
    parser.add_argument("--report", required=True, choices=list(REPORTS), help="Which report to run")
    parser.add_argument("--from", dest="start", required=True, type=parse_date, help="Start date YYYY-MM-DD")
    parser.add_argument("--to", dest="end", required=True, type=parse_date, help="End date YYYY-MM-DD (included)")
    args = parser.parse_args()

    config.setup_logging()
    try:
        df = run_report(args.report, args.start, args.end)
        path = save_csv(df, f"{args.report}_{args.start}_to_{args.end}.csv")
        print(f"Done: {len(df)} rows saved to {path}")
    except ValueError as err:
        print(f"Input error: {err}")
        sys.exit(2)
    except Exception:
        logger.exception("Report failed")
        print("Report failed. See the log above for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()
