-- ============================================================
--  InsureViz — Schema & Analytical Queries
--  Database: SQLite / PostgreSQL compatible
-- ============================================================

-- ── TABLE DEFINITIONS ────────────────────────────────────────

CREATE TABLE IF NOT EXISTS customers (
    customer_id   TEXT PRIMARY KEY,
    name          TEXT,
    age           INTEGER,
    gender        TEXT,
    state         TEXT,
    city          TEXT,
    email         TEXT,
    phone         TEXT,
    credit_score  INTEGER,
    member_since  DATE
);

CREATE TABLE IF NOT EXISTS policies (
    policy_id        TEXT PRIMARY KEY,
    customer_id      TEXT REFERENCES customers(customer_id),
    product_line     TEXT,
    annual_premium   NUMERIC(10,2),
    coverage_amount  NUMERIC(12,2),
    deductible       NUMERIC(8,2),
    start_date       DATE,
    end_date         DATE,
    status           TEXT,
    agent_id         TEXT
);

CREATE TABLE IF NOT EXISTS claims (
    claim_id         TEXT PRIMARY KEY,
    policy_id        TEXT REFERENCES policies(policy_id),
    product_line     TEXT,
    date_filed       DATE,
    cause            TEXT,
    claim_amount     NUMERIC(12,2),
    approved_amount  NUMERIC(12,2),
    days_to_close    INTEGER,
    status           TEXT,
    fraud_flag       INTEGER,   -- 0 = clean, 1 = flagged
    adjuster_id      TEXT
);

-- ── INDEXES ───────────────────────────────────────────────────

CREATE INDEX IF NOT EXISTS idx_claims_policy   ON claims(policy_id);
CREATE INDEX IF NOT EXISTS idx_claims_date     ON claims(date_filed);
CREATE INDEX IF NOT EXISTS idx_policies_cust   ON policies(customer_id);
CREATE INDEX IF NOT EXISTS idx_policies_line   ON policies(product_line);


-- ============================================================
--  ANALYTICAL QUERIES
-- ============================================================

-- ── Q1: Loss Ratio by Product Line ───────────────────────────
-- Loss Ratio = Total Approved Claims / Total Premiums Collected
SELECT
    p.product_line,
    COUNT(DISTINCT p.policy_id)                    AS active_policies,
    SUM(p.annual_premium)                          AS total_premiums,
    SUM(c.approved_amount)                         AS total_paid_claims,
    ROUND(
        SUM(c.approved_amount) * 100.0
        / NULLIF(SUM(p.annual_premium), 0), 1
    )                                              AS loss_ratio_pct
FROM policies p
LEFT JOIN claims c ON c.policy_id = p.policy_id
WHERE p.status = 'Active'
GROUP BY p.product_line
ORDER BY loss_ratio_pct DESC;


-- ── Q2: Monthly Claims Volume & Avg Cost (last 24 months) ────
SELECT
    STRFTIME('%Y-%m', date_filed)  AS month,
    product_line,
    COUNT(*)                       AS claim_count,
    ROUND(AVG(claim_amount), 2)    AS avg_claim_cost,
    SUM(claim_amount)              AS total_claim_cost
FROM claims
WHERE date_filed >= DATE('now', '-24 months')
GROUP BY month, product_line
ORDER BY month, product_line;


-- ── Q3: Top Claim Causes by Frequency & Cost ─────────────────
SELECT
    product_line,
    cause,
    COUNT(*)                         AS claim_count,
    ROUND(AVG(claim_amount), 2)      AS avg_cost,
    SUM(claim_amount)                AS total_cost,
    ROUND(
        COUNT(*) * 100.0
        / SUM(COUNT(*)) OVER (PARTITION BY product_line), 1
    )                                AS pct_of_line
FROM claims
GROUP BY product_line, cause
ORDER BY product_line, claim_count DESC;


-- ── Q4: Customer Risk Scoring ─────────────────────────────────
-- Score factors: claim frequency, avg claim cost, fraud flags, credit score
WITH customer_stats AS (
    SELECT
        cu.customer_id,
        cu.name,
        cu.age,
        cu.state,
        cu.credit_score,
        COUNT(DISTINCT p.policy_id)          AS policy_count,
        COUNT(cl.claim_id)                   AS total_claims,
        COALESCE(SUM(cl.fraud_flag), 0)      AS fraud_flags,
        COALESCE(AVG(cl.claim_amount), 0)    AS avg_claim_cost,
        COALESCE(SUM(cl.claim_amount), 0)    AS lifetime_claim_cost
    FROM customers cu
    LEFT JOIN policies p  ON p.customer_id = cu.customer_id
    LEFT JOIN claims   cl ON cl.policy_id  = p.policy_id
    GROUP BY cu.customer_id, cu.name, cu.age, cu.state, cu.credit_score
),
scored AS (
    SELECT *,
        -- Higher score = higher risk
        ROUND(
              (total_claims    * 10.0)
            + (fraud_flags     * 50.0)
            + (avg_claim_cost  /  500.0)
            - (credit_score    /   50.0)
            + (CASE WHEN age < 25 THEN 15 WHEN age > 70 THEN 10 ELSE 0 END)
        , 1) AS risk_score
    FROM customer_stats
)
SELECT *,
    CASE
        WHEN risk_score >= 80 THEN 'High'
        WHEN risk_score >= 40 THEN 'Medium'
        ELSE 'Low'
    END AS risk_tier
FROM scored
ORDER BY risk_score DESC
LIMIT 50;


-- ── Q5: Fraud Detection — Flagged Claims Analysis ─────────────
SELECT
    product_line,
    COUNT(*)                                   AS total_claims,
    SUM(fraud_flag)                            AS flagged_claims,
    ROUND(SUM(fraud_flag) * 100.0 / COUNT(*), 2) AS fraud_rate_pct,
    ROUND(AVG(CASE WHEN fraud_flag = 1 THEN claim_amount END), 2) AS avg_flagged_cost,
    ROUND(AVG(CASE WHEN fraud_flag = 0 THEN claim_amount END), 2) AS avg_clean_cost
FROM claims
GROUP BY product_line
ORDER BY fraud_rate_pct DESC;


-- ── Q6: Agent Performance ─────────────────────────────────────
SELECT
    p.agent_id,
    p.product_line,
    COUNT(DISTINCT p.policy_id)        AS policies_written,
    SUM(p.annual_premium)              AS total_premium_written,
    COUNT(c.claim_id)                  AS claims_on_book,
    ROUND(AVG(c.days_to_close), 1)     AS avg_days_to_close,
    SUM(c.fraud_flag)                  AS fraud_flags_on_book
FROM policies p
LEFT JOIN claims c ON c.policy_id = p.policy_id
GROUP BY p.agent_id, p.product_line
ORDER BY total_premium_written DESC
LIMIT 20;


-- ── Q7: Claims Closure Efficiency ────────────────────────────
SELECT
    CASE
        WHEN days_to_close <= 7  THEN '0-7 days'
        WHEN days_to_close <= 14 THEN '8-14 days'
        WHEN days_to_close <= 30 THEN '15-30 days'
        WHEN days_to_close <= 60 THEN '31-60 days'
        ELSE '60+ days'
    END                  AS closure_bucket,
    product_line,
    COUNT(*)             AS claim_count,
    ROUND(AVG(claim_amount), 2) AS avg_cost
FROM claims
WHERE status = 'Closed'
GROUP BY closure_bucket, product_line
ORDER BY product_line, MIN(days_to_close);


-- ── Q8: State-Level Risk Exposure ────────────────────────────
SELECT
    cu.state,
    COUNT(DISTINCT cu.customer_id)     AS customers,
    COUNT(DISTINCT p.policy_id)        AS policies,
    SUM(p.annual_premium)              AS total_premium,
    SUM(p.coverage_amount)             AS total_exposure,
    COUNT(cl.claim_id)                 AS total_claims,
    SUM(cl.claim_amount)               AS total_claim_cost,
    ROUND(
        SUM(cl.claim_amount) * 100.0
        / NULLIF(SUM(p.annual_premium), 0), 1
    )                                  AS loss_ratio_pct
FROM customers cu
JOIN policies p  ON p.customer_id  = cu.customer_id
LEFT JOIN claims cl ON cl.policy_id = p.policy_id
GROUP BY cu.state
ORDER BY total_claim_cost DESC;
