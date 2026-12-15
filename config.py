# Centeral setting. everything comes form .env file
import logging
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
MONGO_URI = os.getenv("MONGO_URI", "")
MONGO_ADMIN_URI = os.getenv("MONGO_ADMIN_URI", "")
DB_NAME = os.getenv("DB_NAME", "insurance_demo")
OUTPUT_DIR = BASE_DIR / os.getenv("OUTPUT_DIR", "outupt")
LOG_DIR = BASE_DIR / "logs"

def steup_logging(log_file=None):
    handlers = [logging.StreamHandler()]
    if log_file:
        Path(log_file).parent.mkdir(parents=True, exists_ok=True)
        handlers.append(logging.FileHandler(log_file))
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=handlers,
        force=True
    )

DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"