# All the database queries
import logging
from datetime import date, datetime, time, timedelta

import pandas as pd
import config

from db import get_db

logger = logging.getLogger(__name__)

MAX_RANGE_DATE = 366    #stops from gettinng old data

# raises exception if date are ont in a good format
def validate_date(start, end):
    if not isinstance(start, date) or not isinstance(end, date):
        raise ValueError("Dates must be real dates (YYYY-MM-DD).")
    if start > end:
        raise ValueError("'from' date must be on or before 'to' date.")
    if (end - start).days > MAX_RANGE_DATE:
        raise ValueError(f"Date range to large (max {MAX_RANGE_DATE} days).")

# matches document created
def _date_filter(start, end):
    start_dt = datetime.combine(start, time.min)
    end_dt = datetime.combine(end + timedelta(days=1), time.min)
    return {"created_at": {"$gte" : start_dt, "$lt": end_dt}}

# 5 aggregation pipeline each return a list of stages
def _policy_count_by_type(start, end):
    return [
        {"$match": _date_filter(start, end)},
        {"$group": {"_id": "$policy_type", "policy_count": {"$sum": 1}}},
        {"$sort": {"policy_count": -1}},
        {"$project": {"_id": 0, "policy_type": "$_id", "policy_count": 1}},
    ]

def _claims_by_status(start, end):
    return [
        {"$match": _date_filter(start, end)},
        {"$group": {
            "_id": "$status",
            "claim_count": {"$sum": 1},
            "total_claim_amount": {"$sum": "$claim_amount"},
        }},
        {"$sort": {"claim_count": 1}},
        {"$project": {
            "_id": 0,
            "status": "$_id",
            "claim_count": 1,
            "total_claim_amount": 1,
        }},
    ]

def _daily_new_policies(start, end):
    return[
        {"$match": _date_filter(start, end)},
        {"$group": {
            "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}},
            "new_policies": {"$sum": 1},
        }},
        {"$sort": {"_id": 1}},
        {"$project": {"_id":0, "day": "$_id", "new_policies": 1}},
    ]

def _premium_by_region(start,end):
    return [
        {"$match": _date_filter(start, end)},
        {"$group": {
            "_id": "$region",
            "total_premium": {"$sum": "$premium"},
            "policy_count": {"$sum": 1},
        }},
        {"$sort": {"total_premium": -1}},
        {"$project": {
            "_id": 0,
            "region": "$_id",
            "total_premium": 1,
            "policy_count": 1,
        }},
    ]

def _top_10_claims(start, end):
    return [
        {"$match": _date_filter(start, end)},
        {"$sort": {"claim_amount": -1}},
        {"$limit": 10},
        {"$project":{
            "_id": 0,
            "claim_id": 1,
            "policy_id": 1,
            "policy_type": 1,
            "status": 1,
            "region": 1,
            "claim_amount": 1,
            "created_at": {"$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}},
        }},
    ]

REPORTS = {
    "policy_count_by_type": {
        "title": "Policy count by type",
        "description": "How many new policies were created, per policy type.",
        "collection": "policies",
        "pipeline": _policy_count_by_type,
        "columns": ["policy_type", "policy_count"],
        "label": "policy_type", "value": "policy_count", "chart": "bar",
    },
    "claims_by_status":{
        "title": "Claims count by status",
        "description": "How many claims were filed, per status, with total amount.",
        "collection": "claims",
        "pipeline": _claims_by_status,
        "columns": ["status", "claim_count", "total_claim_amount"],
        "label": "status", "value": "claim_count", "chart": "bar",
    },
    "daily_new_policies":{
        "title": "Daily new policies",
        "description": "Number of new policies created each day.",
        "collection": "policies",
        "pipeline": _daily_new_policies,
        "columns": ["day", "new_policies"],
        "label": "day", "value": "new_policies", "chart": "line",
    },
    "premium_by_region":{
        "title": "Total premium by region",
        "description": "Sum of premiums of new policies, per region.",
        "collection": "policies",
        "pipeline": _premium_by_region,
        "columns": ["region", "total_premium", "policy_count"],
        "label": "region", "value": "total_premium", "chart": "bar",
    },
    "top_10_claims":{
        "title": "Top 10 claims by amount",
        "description": "The 10 largest claims in the period.",
        "collection": "claims",
        "pipeline": _top_10_claims,
        "columns": ["claim_id", "policy_id", "policy_type", "status", "region", "claim_amount", "created_at"],
        "label": "claim_id", "value": "claim_amount", "chart": "bar",
    }
}

# reun a predefined report an retuen as a pandas dataframe
def run_report(name, start, end):
    if name not in REPORTS:
        raise ValueError(f"Unknown report '{name}'. Allowed: {list(REPORTS)}")
    validate_date(start, end)

    report = REPORTS[name]
    pipeline = report["pipeline"](start, end)
    logger.info("running report=%s from=%s to=%s", name, start, end)

    options = {} if config.DEMO_MODE else {"maxTimeMS": 15000}
    cursor = get_db()[report["collection"]].aggregate(pipeline, **options)
    rows = list(cursor)
    logger.info ("Report %s returned %d rows", name, len(rows))

    df = pd.DataFrame(rows, columns = report["columns"])
    return df.round(2)
