# Creates around 5000 fake records no real dta is used
import random
from datetime import datetime, timedelta, timezone

import config 
from db import get_db

NUM_POLICIES = 3500
NUM_CLAIMS = 1500
DAYS_BACK = 90

POLICY_TYPES = {
    "AUTO": (400, 1500, 15000),
    "HOME": (500, 2200, 40000),
    "Life": (200, 1800, 10000),
    "Health": (900, 4000, 25000),
    "Travel": (30, 300, 3000),
}
REGIONS = ["North", "South", "East", "West", "Central"]
POLICY_STATUS = ["active", "pending", "lapsed", "cancelled"]
POLICY_WEIGHTS = [70, 10, 12, 8]
CALIM_STATUS = ["open", "approved", "paid", "rejected"]
CLAIM_WEIGHTS = [25, 20, 40, 15]

def now_utc():
    return datetime.now(timezone.utc).replace(tzinfo=None)

def random_date():
    return now_utc() - timedelta(seconds=random.randint(0, DAYS_BACK * 86400))

def make_policies():
    policies = []
    for i in range(1, NUM_POLICIES + 1):
        ptype = random.choice(list(POLICY_TYPES))
        low, high, _ = POLICY_TYPES[ptype]
        policies.append({
            "policy_id": f"POL-{i:06d}",
            "policy_type": ptype,
            "status": random.choices(POLICY_STATUS, POLICY_WEIGHTS)[0],
            "premium": round(random.uniform(low, high), 2),
            "region": random.choice(REGIONS),
            "created_at": random_date(),
        })
    return policies

def make_claims(policies):
    claims =[]
    for i in range(1, NUM_CLAIMS + 1):
        policy = random.choice(policies)
        max_claim = POLICY_TYPES[policy["policy_type"]][2]
        claim_date = policy["created_at"] + timedelta(days=random.randint(0, 60), seconds=random.randint(0, 86399))

        claims.append({
            "claim_id": f"CLM-{i:06d}",
            "policy_id": policy["policy_id"],
            "policy_type": policy["policy_type"],
            "region": policy["region"],
            "status": random.choices(CALIM_STATUS, CLAIM_WEIGHTS)[0],
            "claim_amount": round(100 + (random.random() ** 2) * max_claim, 2),
            "created_at": min(claim_date, now_utc()),
        })
    return claims

def seed_database(db):
    random.seed(42)
    
    db.policies.drop()
    db.claims.drop()

    policies = make_policies()
    claims = make_claims(policies)
    db.policies.insert_many(policies)
    db.claims.insert_many(claims)

    db.policies.create_index("created_at")
    db.claims.create_index("created_at")

    return len(policies), len(claims)

def main():
    if config.DEMO_MODE:
        print("DEMO_MODE is on: Fake data is created in memory automatically. Nothing to seed")
        return 
    db = get_db(admin=True)
    n_policies, n_claims = seed_database(db)
    print(f"Inserted {n_policies} policies and {n_claims} claims (ALL FAKE).")

if __name__ == "__main__":
    main()
    