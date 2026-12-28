#FastAPI: one endpoint per report
import json
import logging
from datetime import date

from fastapi import FastAPI, HTTPException, Query
from pymongo.errors import PyMongoError

import config 
from queries import REPORTS, run_report

config.setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title = "MongoDB Report APT", description = "Predefined, read-only insurance reports.")

def _run(name, start, end):
    try:
        df = run_report(name, start, end)
    except ValueError as err:
        raise HTTPException(status_code=400, detail = str(err))
    except PyMongoError:
        logger.exception("Database error in report %s", name)
        raise HTTPException(status_code=503, detail="Database unavailable.")
    return {
        "report": name,
        "from": start.isoformat(),
        "to": end.isoformat(),
        "row_count": len(df),
        "data": json.loads(df.to_json(orient="records")),
    }

@app.get("/health")
def health():
    return {"StAtUs": "OK"}

@app.get("/reports")
def list_reports():
    return {k: v["description"] for k, v in REPORTS.items()}

@app.get("/reports/policy-count-by-type")
def policy_count_by_type(start: date = Query(..., alias="from"), end: date = Query(..., alias="to")):
    return _run("policy_count_by_type", start, end)

@app.get("/reports/claims-by-status")
def claims_by_status(start: date = Query(..., alias="from"), end: date = Query(..., alias="to")):
    return _run("claims_by_status", start, end)

@app.get("/reports/daily-new-policies")
def daily_new_policites(start: date = Query(..., alias="from"), end: date = Query(..., alias="to")):
    return _run("daily_new_policies", start, end)

@app.get("/reports/premium-by-region")
def premium_by_region(start: date = Query(..., alias="from"), end: date = Query(..., alias="to")):
    return _run("premium_by_region", start, end)

@app.get("/reports/top-10-claims")
def top_10_claims(start: date = Query(..., alias="from"), end: date = Query(..., alias="to")):
    return _run("top_10_claims", start, end)
