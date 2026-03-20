"""
InsureViz — Synthetic Insurance Claims Data Generator
Generates realistic insurance claims, policies, and customers datasets.
"""

import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta

fake = Faker()
np.random.seed(42)
random.seed(42)

# ── Config ─────────────────────────────────────────────────────────────────────
N_CUSTOMERS  = 5_000
N_POLICIES   = 7_200
N_CLAIMS     = 14_382

PRODUCT_LINES = ['Auto', 'Home', 'Health', 'Life']
PRODUCT_WEIGHTS = [0.38, 0.29, 0.21, 0.12]

STATES = ['MD', 'VA', 'DC', 'PA', 'NC', 'NY', 'FL', 'TX', 'CA', 'OH']

CAUSE_MAP = {
    'Auto':   ['Collision', 'Theft', 'Liability', 'Weather', 'Vandalism'],
    'Home':   ['Water Damage', 'Wind/Hail', 'Fire', 'Theft', 'Flood'],
    'Health': ['Hospitalization', 'Prescription', 'Surgery', 'Emergency', 'Dental'],
    'Life':   ['Natural Cause', 'Accident', 'Critical Illness', 'Disability'],
}

CAUSE_WEIGHTS = {
    'Auto':   [0.38, 0.22, 0.20, 0.12, 0.08],
    'Home':   [0.30, 0.28, 0.18, 0.14, 0.10],
    'Health': [0.35, 0.28, 0.20, 0.10, 0.07],
    'Life':   [0.45, 0.25, 0.18, 0.12],
}

COST_PARAMS = {
    'Auto':   (7200,  3500),
    'Home':   (11200, 5000),
    'Health': (6800,  3200),
    'Life':   (14500, 6000),
}

PREMIUM_PARAMS = {
    'Auto':   (1800,  400),
    'Home':   (2200,  600),
    'Health': (4800,  900),
    'Life':   (1500,  300),
}

STATUS_OPTIONS = ['Closed', 'Open', 'Under Review', 'Denied']
STATUS_WEIGHTS = [0.70, 0.12, 0.10, 0.08]

# ── Customers ──────────────────────────────────────────────────────────────────
def make_customers():
    rows = []
    for i in range(N_CUSTOMERS):
        age = int(np.random.normal(45, 14))
        age = max(18, min(85, age))
        rows.append({
            'customer_id': f'C-{10000+i}',
            'name':        fake.name(),
            'age':         age,
            'gender':      random.choice(['M', 'F', 'Non-binary']),
            'state':       random.choice(STATES),
            'city':        fake.city(),
            'email':       fake.email(),
            'phone':       fake.phone_number(),
            'credit_score':int(np.clip(np.random.normal(680, 90), 300, 850)),
            'member_since': fake.date_between(start_date='-15y', end_date='-1y'),
        })
    return pd.DataFrame(rows)

# ── Policies ───────────────────────────────────────────────────────────────────
def make_policies(customers):
    cids = customers['customer_id'].tolist()
    rows = []
    for i in range(N_POLICIES):
        line = random.choices(PRODUCT_LINES, PRODUCT_WEIGHTS)[0]
        mu, sig = PREMIUM_PARAMS[line]
        premium = max(300, int(np.random.normal(mu, sig)))
        start = fake.date_between(start_date='-8y', end_date='-6m')
        end   = start + timedelta(days=365)
        rows.append({
            'policy_id':       f'P-{50000+i}',
            'customer_id':     random.choice(cids),
            'product_line':    line,
            'annual_premium':  premium,
            'coverage_amount': premium * random.randint(5, 30),
            'deductible':      random.choice([250, 500, 1000, 2000, 5000]),
            'start_date':      start,
            'end_date':        end,
            'status':          random.choices(['Active','Lapsed','Cancelled'],[0.82,0.11,0.07])[0],
            'agent_id':        f'A-{random.randint(100,199)}',
        })
    return pd.DataFrame(rows)

# ── Claims ─────────────────────────────────────────────────────────────────────
def make_claims(policies):
    pids  = policies['policy_id'].tolist()
    pmap  = policies.set_index('policy_id')[['product_line','annual_premium']].to_dict('index')
    rows  = []
    for i in range(N_CLAIMS):
        pid  = random.choice(pids)
        line = pmap[pid]['product_line']
        prem = pmap[pid]['annual_premium']
        mu, sig = COST_PARAMS[line]
        cost = max(100, int(np.random.lognormal(np.log(mu), 0.6)))
        causes = CAUSE_MAP[line]
        cause  = random.choices(causes, CAUSE_WEIGHTS[line])[0]
        filed  = fake.date_between(start_date='-2y', end_date='today')
        days_open = int(np.random.exponential(22))
        is_fraud = int(
            (cost > prem * 4) or
            (days_open > 90 and random.random() < 0.15) or
            (random.random() < 0.03)
        )
        rows.append({
            'claim_id':       f'CLM-{200000+i}',
            'policy_id':      pid,
            'product_line':   line,
            'date_filed':     filed,
            'cause':          cause,
            'claim_amount':   cost,
            'approved_amount':int(cost * random.uniform(0.60, 1.0)) if random.random() > 0.08 else 0,
            'days_to_close':  days_open,
            'status':         random.choices(STATUS_OPTIONS, STATUS_WEIGHTS)[0],
            'fraud_flag':     is_fraud,
            'adjuster_id':    f'ADJ-{random.randint(200,249)}',
        })
    return pd.DataFrame(rows)

# ── Run & Save ─────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    print("Generating customers...")
    customers = make_customers()
    customers.to_csv('customers.csv', index=False)

    print("Generating policies...")
    policies = make_policies(customers)
    policies.to_csv('policies.csv', index=False)

    print("Generating claims...")
    claims = make_claims(policies)
    claims.to_csv('claims.csv', index=False)

    print(f"Done — {len(customers):,} customers | {len(policies):,} policies | {len(claims):,} claims")
