"""
InsureViz — Python Analysis Pipeline
Loads data, cleans it, engineers features, trains risk model, and exports results.
Run this after generate_data.py.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import sqlite3
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, roc_auc_score

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, '..', 'data')
OUT  = os.path.join(BASE, '..', 'outputs')
os.makedirs(OUT, exist_ok=True)

PRODUCT_LINES = ['Auto', 'Home', 'Health', 'Life']
PALETTE = {
    'Auto':   '#378ADD',
    'Home':   '#1D9E75',
    'Health': '#D4537E',
    'Life':   '#EF9F27',
}
LINE_COLORS = list(PALETTE.values())
sns.set_theme(style='whitegrid', font_scale=1.05)

# ══════════════════════════════════════════════════════════════════════════════
# 1. LOAD & CLEAN DATA
# ══════════════════════════════════════════════════════════════════════════════
print("Loading data...")
customers = pd.read_csv(os.path.join(DATA, 'customers.csv'), parse_dates=['member_since'])
policies  = pd.read_csv(os.path.join(DATA, 'policies.csv'),  parse_dates=['start_date','end_date'])
claims    = pd.read_csv(os.path.join(DATA, 'claims.csv'),    parse_dates=['date_filed'])

# Basic cleaning
claims['approved_amount'] = claims['approved_amount'].fillna(0)
claims['days_to_close']   = claims['days_to_close'].clip(upper=365)
claims['year']  = claims['date_filed'].dt.year
claims['month'] = claims['date_filed'].dt.to_period('M')

print(f"  Customers : {len(customers):,}")
print(f"  Policies  : {len(policies):,}")
print(f"  Claims    : {len(claims):,}")

# ══════════════════════════════════════════════════════════════════════════════
# 2. FEATURE ENGINEERING
# ══════════════════════════════════════════════════════════════════════════════
print("\nEngineering features...")

# Join claims → policies → customers
merged = (
    claims
    .merge(policies[['policy_id','customer_id','product_line','annual_premium','deductible']], on='policy_id')
    .merge(customers[['customer_id','age','credit_score','state']], on='customer_id')
)

# Derived fields
merged['cost_per_premium']    = merged['claim_amount'] / merged['annual_premium'].replace(0, np.nan)
merged['approval_rate']       = merged['approved_amount'] / merged['claim_amount'].replace(0, np.nan)
merged['above_deductible']    = (merged['claim_amount'] > merged['deductible']).astype(int)
merged['high_cost_flag']      = (merged['claim_amount'] > merged['annual_premium'] * 3).astype(int)

print(f"  Merged dataset shape: {merged.shape}")

# ══════════════════════════════════════════════════════════════════════════════
# 3. KPI SUMMARY
# ══════════════════════════════════════════════════════════════════════════════
print("\nComputing KPIs...")

total_premiums = policies['annual_premium'].sum()
total_claims   = claims['approved_amount'].sum()
loss_ratio     = total_claims / total_premiums * 100
avg_claim_cost = claims['claim_amount'].mean()
fraud_rate     = claims['fraud_flag'].mean() * 100

kpis = {
    'Total Claims':      f"{len(claims):,}",
    'Total Premium ($)': f"${total_premiums:,.0f}",
    'Total Paid ($)':    f"${total_claims:,.0f}",
    'Loss Ratio':        f"{loss_ratio:.1f}%",
    'Avg Claim Cost':    f"${avg_claim_cost:,.0f}",
    'Fraud Flag Rate':   f"{fraud_rate:.1f}%",
}
for k, v in kpis.items():
    print(f"  {k:<22} {v}")

# ══════════════════════════════════════════════════════════════════════════════
# 4. VISUALIZATIONS
# ══════════════════════════════════════════════════════════════════════════════
print("\nGenerating charts...")

# ── Fig 1: Loss Ratio by Product Line ────────────────────────
lr = (
    policies.merge(claims[['policy_id','approved_amount']], on='policy_id', how='left')
    .fillna({'approved_amount': 0})
    .groupby('product_line')
    .apply(lambda x: x['approved_amount'].sum() / x['annual_premium'].sum() * 100)
    .reset_index(name='loss_ratio')
    .sort_values('loss_ratio', ascending=False)
)

fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.barh(lr['product_line'], lr['loss_ratio'],
               color=[PALETTE[l] for l in lr['product_line']], edgecolor='none', height=0.55)
for bar, val in zip(bars, lr['loss_ratio']):
    ax.text(val + 0.5, bar.get_y() + bar.get_height()/2, f'{val:.1f}%',
            va='center', fontsize=10, fontweight='500')
ax.axvline(100, color='#E24B4A', lw=1.2, ls='--', label='100% threshold')
ax.set_xlabel('Loss Ratio (%)')
ax.set_title('Loss Ratio by Product Line', fontsize=13, fontweight='500', pad=12)
ax.legend(fontsize=9)
ax.set_xlim(0, lr['loss_ratio'].max() * 1.18)
sns.despine(left=True)
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'fig1_loss_ratio.png'), dpi=150)
plt.close()

# ── Fig 2: Monthly Claims Volume ────────────────────────────
monthly = (
    claims.groupby(['month', 'product_line'])
    .size().reset_index(name='count')
)
monthly['month_dt'] = monthly['month'].dt.to_timestamp()
recent = monthly[monthly['month_dt'] >= pd.Timestamp('2023-01-01')]

fig, ax = plt.subplots(figsize=(10, 4))
for line, grp in recent.groupby('product_line'):
    ax.plot(grp['month_dt'], grp['count'], label=line,
            color=PALETTE[line], lw=2, marker='o', markersize=3)
ax.set_title('Monthly Claims Volume by Product Line', fontsize=13, fontweight='500', pad=12)
ax.set_xlabel('')
ax.set_ylabel('Number of Claims')
ax.legend(loc='upper left', fontsize=9)
sns.despine()
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'fig2_monthly_volume.png'), dpi=150)
plt.close()

# ── Fig 3: Top Claim Causes ──────────────────────────────────
causes = (
    claims.groupby(['product_line', 'cause'])
    .agg(count=('claim_id','count'), avg_cost=('claim_amount','mean'))
    .reset_index()
    .sort_values(['product_line','count'], ascending=[True, False])
)

fig, axes = plt.subplots(2, 2, figsize=(11, 8))
for ax, (line, grp) in zip(axes.flatten(), causes.groupby('product_line')):
    top = grp.head(5).sort_values('count')
    ax.barh(top['cause'], top['count'], color=PALETTE[line], edgecolor='none', height=0.55)
    ax.set_title(line, fontsize=11, fontweight='500')
    ax.set_xlabel('Claim Count')
    sns.despine(ax=ax, left=True)
fig.suptitle('Top Claim Causes by Product Line', fontsize=13, fontweight='500', y=1.01)
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'fig3_claim_causes.png'), dpi=150, bbox_inches='tight')
plt.close()

# ── Fig 4: Claim Cost Distribution ──────────────────────────
fig, axes = plt.subplots(1, 4, figsize=(13, 4), sharey=False)
for ax, line in zip(axes, PRODUCT_LINES):
    vals = claims.loc[claims['product_line'] == line, 'claim_amount']
    ax.hist(vals, bins=40, color=PALETTE[line], edgecolor='none', alpha=0.85)
    ax.set_title(line, fontsize=11, fontweight='500')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'${x/1000:.0f}K'))
    ax.set_xlabel('Claim Amount')
    sns.despine(ax=ax)
fig.suptitle('Claim Cost Distribution by Product Line', fontsize=13, fontweight='500')
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'fig4_cost_distribution.png'), dpi=150)
plt.close()

# ── Fig 5: Fraud Rate by Product Line ───────────────────────
fraud = (
    claims.groupby('product_line')['fraud_flag']
    .agg(['sum','count'])
    .assign(fraud_rate=lambda d: d['sum']/d['count']*100)
    .reset_index()
    .sort_values('fraud_rate', ascending=False)
)

fig, ax = plt.subplots(figsize=(6, 3.5))
bars = ax.bar(fraud['product_line'], fraud['fraud_rate'],
              color=[PALETTE[l] for l in fraud['product_line']], edgecolor='none', width=0.5)
for bar, val in zip(bars, fraud['fraud_rate']):
    ax.text(bar.get_x() + bar.get_width()/2, val + 0.1, f'{val:.1f}%',
            ha='center', va='bottom', fontsize=10)
ax.set_title('Fraud Flag Rate by Product Line', fontsize=13, fontweight='500', pad=12)
ax.set_ylabel('Fraud Rate (%)')
ax.set_ylim(0, fraud['fraud_rate'].max() * 1.3)
sns.despine()
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'fig5_fraud_rate.png'), dpi=150)
plt.close()

# ── Fig 6: State-Level Loss Ratio ───────────────────────────
state_lr = (
    policies.merge(customers[['customer_id','state']], on='customer_id')
    .merge(claims[['policy_id','approved_amount']], on='policy_id', how='left')
    .fillna({'approved_amount': 0})
    .groupby('state')
    .apply(lambda x: x['approved_amount'].sum() / x['annual_premium'].sum() * 100)
    .reset_index(name='loss_ratio')
    .sort_values('loss_ratio', ascending=False)
)

fig, ax = plt.subplots(figsize=(8, 4))
colors = ['#E24B4A' if v >= 70 else '#378ADD' for v in state_lr['loss_ratio']]
ax.bar(state_lr['state'], state_lr['loss_ratio'], color=colors, edgecolor='none', width=0.6)
ax.axhline(70, color='#E24B4A', lw=1.2, ls='--', label='70% alert threshold')
ax.set_title('Loss Ratio by State', fontsize=13, fontweight='500', pad=12)
ax.set_ylabel('Loss Ratio (%)')
ax.legend(fontsize=9)
sns.despine()
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'fig6_state_loss_ratio.png'), dpi=150)
plt.close()

print("  6 charts saved to outputs/")

# ══════════════════════════════════════════════════════════════════════════════
# 5. RISK SCORING MODEL
# ══════════════════════════════════════════════════════════════════════════════
print("\nTraining fraud detection model...")

# Customer-level features
customer_features = (
    merged.groupby('customer_id')
    .agg(
        total_claims       = ('claim_id',       'count'),
        avg_claim_cost     = ('claim_amount',   'mean'),
        max_claim_cost     = ('claim_amount',   'max'),
        total_fraud_flags  = ('fraud_flag',     'sum'),
        avg_days_to_close  = ('days_to_close',  'mean'),
        cost_per_premium   = ('cost_per_premium','mean'),
        age                = ('age',             'first'),
        credit_score       = ('credit_score',    'first'),
    )
    .reset_index()
)
customer_features['fraud_flag'] = (customer_features['total_fraud_flags'] > 0).astype(int)

features = ['total_claims','avg_claim_cost','max_claim_cost','avg_days_to_close',
            'cost_per_premium','age','credit_score']
X = customer_features[features].fillna(0)
y = customer_features['fraud_flag']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

model = RandomForestClassifier(n_estimators=150, max_depth=8, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)

y_pred  = model.predict(X_test)
y_proba = model.predict_proba(X_test)[:,1]
auc     = roc_auc_score(y_test, y_proba)

print(f"  ROC-AUC: {auc:.3f}")
print("\n" + classification_report(y_test, y_pred, target_names=['Clean','Fraud']))

# Feature importance chart
importances = pd.Series(model.feature_importances_, index=features).sort_values()
fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(importances.index, importances.values, color='#378ADD', edgecolor='none', height=0.55)
ax.set_title('Feature Importance — Fraud Detection Model', fontsize=13, fontweight='500', pad=12)
ax.set_xlabel('Importance Score')
sns.despine(left=True)
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'fig7_feature_importance.png'), dpi=150)
plt.close()

# Assign risk tiers
customer_features['fraud_probability'] = model.predict_proba(X)[:,1]
customer_features['risk_tier'] = pd.cut(
    customer_features['fraud_probability'],
    bins=[0, 0.33, 0.66, 1.0],
    labels=['Low', 'Medium', 'High']
)

print("\n  Risk tier distribution:")
print(customer_features['risk_tier'].value_counts())

# ══════════════════════════════════════════════════════════════════════════════
# 6. EXPORT RESULTS TO SQLITE
# ══════════════════════════════════════════════════════════════════════════════
print("\nExporting to SQLite database...")
db_path = os.path.join(OUT, 'insureviz.db')
conn = sqlite3.connect(db_path)

claims_export = claims.copy()
claims_export["month"] = claims_export["month"].astype(str)
customers.to_sql("customers", conn, if_exists="replace", index=False)
policies.to_sql("policies",  conn, if_exists="replace", index=False)
claims_export.to_sql("claims", conn, if_exists="replace", index=False)
customer_features.to_sql('customer_risk_scores', conn, if_exists='replace', index=False)

conn.close()
print(f"  Database saved: {db_path}")

# ══════════════════════════════════════════════════════════════════════════════
# 7. EXPORT ANALYSIS RESULTS CSV
# ══════════════════════════════════════════════════════════════════════════════
# Monthly summary
monthly_summary = (
    claims.groupby(['year','month','product_line'])
    .agg(claim_count=('claim_id','count'), total_cost=('claim_amount','sum'), avg_cost=('claim_amount','mean'))
    .reset_index()
)
monthly_summary['month'] = monthly_summary['month'].astype(str)
monthly_summary.to_csv(os.path.join(OUT, 'monthly_summary.csv'), index=False)

# Risk scores
customer_features.to_csv(os.path.join(OUT, 'customer_risk_scores.csv'), index=False)

print("\nAll analysis complete. Outputs saved to /outputs/")
print("=" * 50)
