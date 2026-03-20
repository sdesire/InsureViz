"""
InsureViz — Excel Dashboard Builder
Creates a professional multi-sheet Excel workbook with KPIs, analysis tables, and charts.
"""

import pandas as pd
import numpy as np
import os
from openpyxl import Workbook
from openpyxl.styles import (Font, PatternFill, Alignment, Border, Side,
                              GradientFill)
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.series import DataPoint
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.formatting.rule import ColorScaleRule, DataBarRule

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, '..', 'data')
OUT  = os.path.join(BASE, '..', 'outputs')

# ── Load data ──────────────────────────────────────────────────────────────────
customers = pd.read_csv(os.path.join(DATA, 'customers.csv'), parse_dates=['member_since'])
policies  = pd.read_csv(os.path.join(DATA, 'policies.csv'),  parse_dates=['start_date','end_date'])
claims    = pd.read_csv(os.path.join(DATA, 'claims.csv'),    parse_dates=['date_filed'])
risk_scores = pd.read_csv(os.path.join(OUT, 'customer_risk_scores.csv'))

claims['year']  = claims['date_filed'].dt.year
claims['month'] = claims['date_filed'].dt.to_period('M').astype(str)

# ── Style helpers ──────────────────────────────────────────────────────────────
def hdr(ws, row, col, value, bg='1E3A5F', fg='FFFFFF', bold=True, size=11, wrap=False, center=True):
    c = ws.cell(row=row, column=col, value=value)
    c.font = Font(bold=bold, color=fg, size=size, name='Arial')
    c.fill = PatternFill('solid', start_color=bg)
    c.alignment = Alignment(horizontal='center' if center else 'left',
                             vertical='center', wrap_text=wrap)
    return c

def val(ws, row, col, value, fmt=None, bold=False, color='000000', bg=None, center=False):
    c = ws.cell(row=row, column=col, value=value)
    c.font = Font(bold=bold, color=color, size=10, name='Arial')
    if fmt:
        c.number_format = fmt
    if bg:
        c.fill = PatternFill('solid', start_color=bg)
    c.alignment = Alignment(horizontal='center' if center else 'left', vertical='center')
    return c

def border_range(ws, min_row, min_col, max_row, max_col, color='CCCCCC'):
    thin = Side(style='thin', color=color)
    for row in ws.iter_rows(min_row=min_row, max_row=max_row, min_col=min_col, max_col=max_col):
        for cell in row:
            cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)

def set_col_widths(ws, widths):
    for col, w in widths.items():
        ws.column_dimensions[col].width = w

def section_title(ws, row, col, text, span=6):
    c = ws.cell(row=row, column=col, value=text)
    c.font = Font(bold=True, size=12, color='1E3A5F', name='Arial')
    c.alignment = Alignment(horizontal='left', vertical='center')
    ws.row_dimensions[row].height = 22

wb = Workbook()

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 1: EXECUTIVE SUMMARY
# ══════════════════════════════════════════════════════════════════════════════
ws1 = wb.active
ws1.title = 'Executive Summary'
ws1.sheet_view.showGridLines = False
ws1.row_dimensions[1].height = 45

# Title bar
for col in range(1, 10):
    ws1.cell(row=1, column=col).fill = PatternFill('solid', start_color='1E3A5F')
ws1.merge_cells('A1:I1')
c = ws1['A1']
c.value = 'InsureViz — Insurance Claims & Risk Analytics Dashboard'
c.font = Font(bold=True, size=16, color='FFFFFF', name='Arial')
c.alignment = Alignment(horizontal='center', vertical='center')

ws1.merge_cells('A2:I2')
ws1['A2'].value = 'Fiscal Year 2024  |  All Product Lines  |  Prepared by: Data Analytics Team'
ws1['A2'].font = Font(size=10, color='AAAAAA', name='Arial')
ws1['A2'].alignment = Alignment(horizontal='center', vertical='center')
ws1['A2'].fill = PatternFill('solid', start_color='1E3A5F')
ws1.row_dimensions[2].height = 18

ws1.row_dimensions[3].height = 12

# ── KPI Cards (row 4-7) ──────────────────────────────────────────────────────
kpi_data = [
    ('Total Claims', len(claims), '#,##0', '2176AE', 'FFFFFF'),
    ('Avg Claim Cost', claims['claim_amount'].mean(), '$#,##0', '1D7A55', 'FFFFFF'),
    ('Fraud Flag Rate', claims['fraud_flag'].mean(), '0.0%', 'B04060', 'FFFFFF'),
    ('Active Policies', len(policies[policies['status']=='Active']), '#,##0', 'C47B10', 'FFFFFF'),
]

col_starts = [1, 3, 5, 7]
for (label, value, fmt, bg, fg), start_col in zip(kpi_data, col_starts):
    ws1.merge_cells(start_row=4, end_row=4, start_column=start_col, end_column=start_col+1)
    ws1.merge_cells(start_row=5, end_row=5, start_column=start_col, end_column=start_col+1)
    ws1.merge_cells(start_row=6, end_row=6, start_column=start_col, end_column=start_col+1)

    lbl_cell = ws1.cell(row=4, column=start_col, value=label)
    lbl_cell.font = Font(size=9, color='AAAAAA', name='Arial')
    lbl_cell.fill = PatternFill('solid', start_color='F5F5F5')
    lbl_cell.alignment = Alignment(horizontal='center', vertical='center')

    val_cell = ws1.cell(row=5, column=start_col, value=value)
    val_cell.font = Font(bold=True, size=18, color=bg, name='Arial')
    val_cell.fill = PatternFill('solid', start_color='F5F5F5')
    val_cell.number_format = fmt
    val_cell.alignment = Alignment(horizontal='center', vertical='center')

    ws1.cell(row=6, column=start_col).fill = PatternFill('solid', start_color=bg)
    ws1.merge_cells(start_row=6, end_row=6, start_column=start_col, end_column=start_col+1)

    ws1.row_dimensions[4].height = 16
    ws1.row_dimensions[5].height = 32
    ws1.row_dimensions[6].height = 6

ws1.row_dimensions[7].height = 18

# ── Loss Ratio by Product Line table ────────────────────────────────────────
section_title(ws1, 8, 1, 'Loss Ratio by Product Line')
ws1.row_dimensions[8].height = 24

headers = ['Product Line', 'Policies', 'Annual Premiums', 'Claims Paid', 'Loss Ratio']
for i, h in enumerate(headers):
    hdr(ws1, 9, i+1, h)
ws1.row_dimensions[9].height = 22

lr_data = (
    policies.merge(claims[['policy_id','approved_amount']], on='policy_id', how='left')
    .fillna({'approved_amount': 0})
    .groupby('product_line')
    .agg(policies_count=('policy_id','count'),
         total_premiums=('annual_premium','sum'),
         total_paid=('approved_amount','sum'))
    .assign(loss_ratio=lambda d: d['total_paid']/d['total_premiums'])
    .reset_index()
    .sort_values('loss_ratio', ascending=False)
)

row_colors = ['FFFFFF', 'F0F4FA']
for i, (_, r) in enumerate(lr_data.iterrows()):
    bg = row_colors[i % 2]
    row = 10 + i
    val(ws1, row, 1, r['product_line'], bold=True, bg=bg)
    val(ws1, row, 2, r['policies_count'], '#,##0', bg=bg, center=True)
    val(ws1, row, 3, r['total_premiums'], '$#,##0', bg=bg)
    val(ws1, row, 4, r['total_paid'], '$#,##0', bg=bg)
    val(ws1, row, 5, r['loss_ratio'], '0.0%', bold=True,
        color='C0392B' if r['loss_ratio'] > 0.7 else '1D7A55', bg=bg, center=True)
    ws1.row_dimensions[row].height = 18

border_range(ws1, 9, 1, 9 + len(lr_data), 5)

# totals row
tr = 10 + len(lr_data)
hdr(ws1, tr, 1, 'TOTAL', bg='E8EEF5', fg='1E3A5F')
for col, formula in [(2, f'=SUM(B10:B{tr-1})'), (3, f'=SUM(C10:C{tr-1})'),
                     (4, f'=SUM(D10:D{tr-1})'), (5, f'=D{tr}/C{tr}')]:
    c = ws1.cell(row=tr, column=col, value=formula)
    c.font = Font(bold=True, size=10, name='Arial', color='1E3A5F')
    c.fill = PatternFill('solid', start_color='E8EEF5')
    c.number_format = '#,##0' if col <= 2 else ('$#,##0' if col <= 4 else '0.0%')
    c.alignment = Alignment(horizontal='center' if col in [2,5] else 'left', vertical='center')
ws1.row_dimensions[tr].height = 20

# ── Top Claim Causes table ───────────────────────────────────────────────────
section_title(ws1, tr+2, 1, 'Top Claim Causes')
cause_summary = (
    claims.groupby('cause')
    .agg(count=('claim_id','count'), total=('claim_amount','sum'), avg=('claim_amount','mean'))
    .reset_index()
    .sort_values('count', ascending=False)
    .head(8)
)

cause_headers = ['Cause', 'Claim Count', 'Total Cost', 'Avg Cost']
for i, h in enumerate(cause_headers):
    hdr(ws1, tr+3, i+1, h)
ws1.row_dimensions[tr+3].height = 22

for i, (_, r) in enumerate(cause_summary.iterrows()):
    bg = row_colors[i % 2]
    row = tr + 4 + i
    val(ws1, row, 1, r['cause'], bg=bg)
    val(ws1, row, 2, r['count'], '#,##0', bg=bg, center=True)
    val(ws1, row, 3, r['total'], '$#,##0', bg=bg)
    val(ws1, row, 4, r['avg'], '$#,##0', bg=bg)
    ws1.row_dimensions[row].height = 18

border_range(ws1, tr+3, 1, tr+3+len(cause_summary), 4)

set_col_widths(ws1, {'A':22,'B':14,'C':20,'D':18,'E':14,'F':14,'G':14,'H':14,'I':14})

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 2: MONTHLY TRENDS
# ══════════════════════════════════════════════════════════════════════════════
ws2 = wb.create_sheet('Monthly Trends')
ws2.sheet_view.showGridLines = False

for col in range(1, 8):
    ws2.cell(row=1, column=col).fill = PatternFill('solid', start_color='1E3A5F')
ws2.merge_cells('A1:G1')
c = ws2['A1']
c.value = 'Monthly Claims Volume & Cost Trends'
c.font = Font(bold=True, size=14, color='FFFFFF', name='Arial')
c.alignment = Alignment(horizontal='center', vertical='center')
ws2.row_dimensions[1].height = 36

monthly = (
    claims.groupby(['month','product_line'])
    .agg(claim_count=('claim_id','count'), total_cost=('claim_amount','sum'), avg_cost=('claim_amount','mean'))
    .reset_index()
    .sort_values('month')
)
monthly_recent = monthly[monthly['month'] >= '2024-01'].copy()

pivot_count = monthly_recent.pivot_table(index='month', columns='product_line', values='claim_count', fill_value=0)
pivot_cost  = monthly_recent.pivot_table(index='month', columns='product_line', values='total_cost',  fill_value=0)

section_title(ws2, 3, 1, 'Monthly Claim Count by Product Line')
lines = list(pivot_count.columns)
hdr(ws2, 4, 1, 'Month')
for i, line in enumerate(lines):
    hdr(ws2, 4, i+2, line)
hdr(ws2, 4, len(lines)+2, 'Total')

for r_idx, (month, row) in enumerate(pivot_count.iterrows()):
    bg = 'FFFFFF' if r_idx % 2 == 0 else 'F0F4FA'
    ws_row = 5 + r_idx
    val(ws2, ws_row, 1, str(month), bg=bg)
    for c_idx, line in enumerate(lines):
        val(ws2, ws_row, c_idx+2, int(row[line]), '#,##0', bg=bg, center=True)
    total_col = len(lines)+2
    row_num = ws_row
    start_col = get_column_letter(2)
    end_col = get_column_letter(len(lines)+1)
    c = ws2.cell(row=ws_row, column=total_col,
                 value=f'=SUM({start_col}{row_num}:{end_col}{row_num})')
    c.font = Font(bold=True, size=10, name='Arial')
    c.number_format = '#,##0'
    c.fill = PatternFill('solid', start_color=bg)
    c.alignment = Alignment(horizontal='center', vertical='center')
    ws2.row_dimensions[ws_row].height = 17

count_end_row = 4 + len(pivot_count)
border_range(ws2, 4, 1, count_end_row, len(lines)+2)

# Chart: line chart of total monthly claims
data_ref = Reference(ws2, min_col=len(lines)+2, min_row=4, max_row=count_end_row)
cats_ref  = Reference(ws2, min_col=1, min_row=5, max_row=count_end_row)

chart1 = LineChart()
chart1.title = 'Monthly Total Claims Volume'
chart1.style = 10
chart1.y_axis.title = 'Claim Count'
chart1.x_axis.title = 'Month'
chart1.add_data(data_ref, titles_from_data=True)
chart1.set_categories(cats_ref)
chart1.width = 22
chart1.height = 14
ws2.add_chart(chart1, f'H4')

set_col_widths(ws2, {'A':12,'B':10,'C':10,'D':10,'E':10,'F':10,'G':10,'H':10})

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 3: RISK SCORES
# ══════════════════════════════════════════════════════════════════════════════
ws3 = wb.create_sheet('Customer Risk Scores')
ws3.sheet_view.showGridLines = False

for col in range(1, 11):
    ws3.cell(row=1, column=col).fill = PatternFill('solid', start_color='1E3A5F')
ws3.merge_cells('A1:J1')
c = ws3['A1']
c.value = 'Customer Risk Score Analysis'
c.font = Font(bold=True, size=14, color='FFFFFF', name='Arial')
c.alignment = Alignment(horizontal='center', vertical='center')
ws3.row_dimensions[1].height = 36

risk_display = risk_scores[[
    'customer_id','total_claims','avg_claim_cost','max_claim_cost',
    'total_fraud_flags','avg_days_to_close','age','credit_score',
    'fraud_probability','risk_tier'
]].copy()
risk_display['fraud_probability'] = risk_display['fraud_probability'].round(3)
risk_display = risk_display.sort_values('fraud_probability', ascending=False).head(100)

col_headers = ['Customer ID','Total Claims','Avg Claim Cost','Max Claim Cost',
               'Fraud Flags','Avg Days to Close','Age','Credit Score',
               'Fraud Probability','Risk Tier']
for i, h in enumerate(col_headers):
    hdr(ws3, 3, i+1, h, wrap=True)
ws3.row_dimensions[3].height = 28

tier_colors = {'High': 'FDECEA', 'Medium': 'FEF3E2', 'Low': 'E8F5E9'}
tier_text   = {'High': 'C0392B', 'Medium': 'E67E22', 'Low': '1D7A55'}

for r_idx, (_, row) in enumerate(risk_display.iterrows()):
    ws_row = 4 + r_idx
    tier = str(row['risk_tier'])
    bg = tier_colors.get(tier, 'FFFFFF')
    val(ws3, ws_row, 1,  row['customer_id'],        bg='FFFFFF')
    val(ws3, ws_row, 2,  int(row['total_claims']),   '#,##0', bg=bg, center=True)
    val(ws3, ws_row, 3,  row['avg_claim_cost'],       '$#,##0', bg=bg)
    val(ws3, ws_row, 4,  row['max_claim_cost'],       '$#,##0', bg=bg)
    val(ws3, ws_row, 5,  int(row['total_fraud_flags']),'#,##0', bg=bg, center=True)
    val(ws3, ws_row, 6,  row['avg_days_to_close'],    '0.0', bg=bg, center=True)
    val(ws3, ws_row, 7,  int(row['age']),             '#,##0', bg=bg, center=True)
    val(ws3, ws_row, 8,  int(row['credit_score']),    '#,##0', bg=bg, center=True)
    val(ws3, ws_row, 9,  row['fraud_probability'],    '0.0%', bold=True,
        color=tier_text.get(tier,'000000'), bg=bg, center=True)
    tc = val(ws3, ws_row, 10, tier, bold=True,
             color=tier_text.get(tier,'000000'), bg=bg, center=True)
    ws3.row_dimensions[ws_row].height = 17

border_range(ws3, 3, 1, 3+len(risk_display), 10)

# Conditional formatting on fraud probability column
from openpyxl.formatting.rule import ColorScaleRule
end_row = 3 + len(risk_display)
ws3.conditional_formatting.add(
    f'I4:I{end_row}',
    ColorScaleRule(start_type='min', start_color='63BE7B',
                   mid_type='percentile', mid_value=50, mid_color='FFEB84',
                   end_type='max', end_color='F8696B')
)

set_col_widths(ws3, {'A':12,'B':13,'C':16,'D':16,'E':12,'F':18,'G':8,'H':13,'I':18,'J':11})

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 4: FRAUD ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
ws4 = wb.create_sheet('Fraud Analysis')
ws4.sheet_view.showGridLines = False

for col in range(1, 9):
    ws4.cell(row=1, column=col).fill = PatternFill('solid', start_color='6B1A1A')
ws4.merge_cells('A1:H1')
c = ws4['A1']
c.value = 'Fraud Detection & Flagged Claims Analysis'
c.font = Font(bold=True, size=14, color='FFFFFF', name='Arial')
c.alignment = Alignment(horizontal='center', vertical='center')
ws4.row_dimensions[1].height = 36

# Fraud summary by product line
fraud_summary = (
    claims.groupby('product_line')
    .agg(total=('claim_id','count'),
         flagged=('fraud_flag','sum'),
         flagged_cost=('claim_amount', lambda x: x[claims.loc[x.index,'fraud_flag']==1].sum()),
         avg_flagged=('claim_amount', lambda x: x[claims.loc[x.index,'fraud_flag']==1].mean()))
    .assign(rate=lambda d: d['flagged']/d['total'])
    .reset_index()
    .sort_values('rate', ascending=False)
)

section_title(ws4, 3, 1, 'Fraud Flag Summary by Product Line')
fraud_headers = ['Product Line','Total Claims','Flagged Claims','Fraud Rate','Flagged Cost','Avg Flagged Cost']
for i, h in enumerate(fraud_headers):
    hdr(ws4, 4, i+1, h, bg='6B1A1A')
ws4.row_dimensions[4].height = 22

for i, (_, r) in enumerate(fraud_summary.iterrows()):
    bg = 'FFFFFF' if i % 2 == 0 else 'FFF5F5'
    row = 5 + i
    val(ws4, row, 1, r['product_line'], bold=True, bg=bg)
    val(ws4, row, 2, int(r['total']),   '#,##0', bg=bg, center=True)
    val(ws4, row, 3, int(r['flagged']), '#,##0', bg=bg, center=True)
    val(ws4, row, 4, r['rate'], '0.0%', bold=True, color='C0392B', bg=bg, center=True)
    val(ws4, row, 5, r['flagged_cost'], '$#,##0', bg=bg)
    val(ws4, row, 6, r['avg_flagged'] if not np.isnan(r['avg_flagged']) else 0, '$#,##0', bg=bg)
    ws4.row_dimensions[row].height = 18

border_range(ws4, 4, 1, 4+len(fraud_summary), 6)

# Pie chart: flagged vs clean
pie_row = 5 + len(fraud_summary) + 2
section_title(ws4, pie_row, 1, 'Flagged vs. Clean Claims')
ws4.cell(row=pie_row+1, column=1, value='Category').font = Font(bold=True, size=10, name='Arial')
ws4.cell(row=pie_row+1, column=2, value='Count').font = Font(bold=True, size=10, name='Arial')
ws4.cell(row=pie_row+2, column=1, value='Flagged')
ws4.cell(row=pie_row+2, column=2, value=int(claims['fraud_flag'].sum()))
ws4.cell(row=pie_row+3, column=1, value='Clean')
ws4.cell(row=pie_row+3, column=2, value=int((claims['fraud_flag']==0).sum()))

pie = PieChart()
pie.title = 'Flagged vs. Clean Claims'
pie.style = 10
pie_data = Reference(ws4, min_col=2, min_row=pie_row+1, max_row=pie_row+3)
pie_cats = Reference(ws4, min_col=1, min_row=pie_row+2, max_row=pie_row+3)
pie.add_data(pie_data, titles_from_data=True)
pie.set_categories(pie_cats)
pt_flagged = DataPoint(idx=0, explosion=10)
pt_flagged.graphicalProperties.solidFill = 'C0392B'
pie.series[0].data_points = [pt_flagged]
pie.width  = 14
pie.height = 14
ws4.add_chart(pie, 'H3')

set_col_widths(ws4, {'A':18,'B':14,'C':15,'D':12,'E':18,'F':20,'G':12,'H':14})

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 5: STATE ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
ws5 = wb.create_sheet('State Analysis')
ws5.sheet_view.showGridLines = False

for col in range(1, 9):
    ws5.cell(row=1, column=col).fill = PatternFill('solid', start_color='1E3A5F')
ws5.merge_cells('A1:H1')
c = ws5['A1']
c.value = 'Geographic Risk Exposure — State-Level Analysis'
c.font = Font(bold=True, size=14, color='FFFFFF', name='Arial')
c.alignment = Alignment(horizontal='center', vertical='center')
ws5.row_dimensions[1].height = 36

state_data = (
    policies
    .merge(customers[['customer_id','state']], on='customer_id')
    .merge(claims[['policy_id','claim_amount','approved_amount','fraud_flag']], on='policy_id', how='left')
    .fillna({'claim_amount':0,'approved_amount':0,'fraud_flag':0})
    .groupby('state')
    .agg(customers_count=('customer_id','nunique'),
         policy_count=('policy_id','nunique'),
         total_premium=('annual_premium','sum'),
         total_claims=('claim_amount','sum'),
         total_paid=('approved_amount','sum'),
         fraud_flags=('fraud_flag','sum'))
    .assign(loss_ratio=lambda d: d['total_paid']/d['total_premium'].replace(0,np.nan))
    .reset_index()
    .sort_values('total_claims', ascending=False)
)

section_title(ws5, 3, 1, 'State-Level Risk Exposure')
state_headers = ['State','Customers','Policies','Total Premium','Total Claims','Claims Paid','Loss Ratio','Fraud Flags']
for i, h in enumerate(state_headers):
    hdr(ws5, 4, i+1, h)
ws5.row_dimensions[4].height = 22

for i, (_, r) in enumerate(state_data.iterrows()):
    bg = 'FFFFFF' if i % 2 == 0 else 'F0F4FA'
    row = 5 + i
    lr = r['loss_ratio'] if not np.isnan(r['loss_ratio']) else 0
    lr_color = 'C0392B' if lr > 0.7 else ('E67E22' if lr > 0.55 else '1D7A55')
    val(ws5, row, 1, r['state'], bold=True, bg=bg, center=True)
    val(ws5, row, 2, int(r['customers_count']), '#,##0', bg=bg, center=True)
    val(ws5, row, 3, int(r['policy_count']),    '#,##0', bg=bg, center=True)
    val(ws5, row, 4, r['total_premium'],        '$#,##0', bg=bg)
    val(ws5, row, 5, r['total_claims'],         '$#,##0', bg=bg)
    val(ws5, row, 6, r['total_paid'],           '$#,##0', bg=bg)
    val(ws5, row, 7, lr, '0.0%', bold=True, color=lr_color, bg=bg, center=True)
    val(ws5, row, 8, int(r['fraud_flags']),     '#,##0', bg=bg, center=True)
    ws5.row_dimensions[row].height = 18

border_range(ws5, 4, 1, 4+len(state_data), 8)

# Bar chart: loss ratio by state
chart_start = 5
chart_end   = 4 + len(state_data)
data_ref  = Reference(ws5, min_col=7, min_row=4, max_row=chart_end)
label_ref = Reference(ws5, min_col=1, min_row=5, max_row=chart_end)

bar = BarChart()
bar.type = 'col'
bar.title = 'Loss Ratio by State'
bar.y_axis.title = 'Loss Ratio'
bar.x_axis.title = 'State'
bar.add_data(data_ref, titles_from_data=True)
bar.set_categories(label_ref)
bar.width  = 24
bar.height = 14
ws5.add_chart(bar, 'J4')

set_col_widths(ws5, {'A':10,'B':12,'C':12,'D':18,'E':18,'F':18,'G':13,'H':13})

# ── Save ───────────────────────────────────────────────────────────────────────
out_path = os.path.join(OUT, 'InsureViz_Dashboard.xlsx')
wb.save(out_path)
print(f"Excel dashboard saved: {out_path}")
