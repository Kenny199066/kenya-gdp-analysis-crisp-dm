# %% 1. Business understanding and setup
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import pdfplumber

BASE = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
OUT = BASE / 'outputs'
OUT.mkdir(exist_ok=True)
PDF = BASE / 'data' / 'knbs_gdp.pdf'
pd.set_option('display.max_columns', None)

# %% 2. Data understanding
with pdfplumber.open(PDF) as pdf:
    tables = {name: pdf.pages[page].extract_tables()[0]
              for name, page in [('nominal', 9), ('real', 10), ('growth', 11)]}
raw = pd.DataFrame(tables['real'])
print('Raw shape:', raw.shape)
print(raw.head())
print(raw.tail())
raw.info()
print('Raw null cells:', raw.isna().sum().sum())
print('Raw duplicate rows:', raw.duplicated().sum())

# %% 3. Data preparation
sectors = ['Agriculture', 'Mining', 'Manufacturing', 'Electricity & Water',
           'Construction', 'Wholesale & Retail', 'Accommodation & Food',
           'Transport & Storage', 'Information & Communication',
           'Financial & Insurance', 'Public Administration',
           'Professional Services', 'Real Estate', 'Education', 'Health', 'Other Services']
columns = ['year', 'quarter'] + sectors + ['fisim', 'all_industries', 'taxes', 'gdp', 'gdp_sa']

def clean(table):
    records = []
    for row in table:
        if not row[0] or not str(row[0]).strip().isdigit():
            continue
        if str(row[1]).splitlines() != ['1', '2', '3', '4']:
            continue
        values = [str(cell or '').splitlines() for cell in row[2:]]
        n = len(values[-2])
        assert n == (2 if int(row[0]) == 2026 else 4)
        assert all(len(cell) == n for cell in values)
        for i in range(n):
            records.append([int(row[0]), i + 1] + [cell[i] for cell in values])
    df = pd.DataFrame(records, columns=columns)
    for col in columns[2:]:
        df[col] = pd.to_numeric(df[col].str.replace(r'\s+', '', regex=True)
                               .str.replace(',', '', regex=False)
                               .str.replace('(', '-', regex=False)
                               .str.replace(')', '', regex=False), errors='raise')
    df['period'] = pd.PeriodIndex(df.year.astype(str) + 'Q' + df.quarter.astype(str), freq='Q')
    return df.sort_values('period').reset_index(drop=True)

nominal, real, growth = [clean(tables[k]) for k in ['nominal', 'real', 'growth']]
for name, df in [('nominal', nominal), ('real', real), ('growth', growth)]:
    assert list(df.period) == list(pd.period_range('2021Q1', '2026Q2', freq='Q'))
    assert not df.isna().any().any()
    print(name, df.shape, 'missing:', df.isna().sum().sum(), 'duplicates:', df.period.duplicated().sum())
    df.to_csv(OUT / f'{name}_clean.csv', index=False)
print(real.tail())

# %% 4. Modelling: descriptive analysis
rates = growth.gdp.to_numpy(dtype=float)
print('GDP mean, median, min, max, population SD:', np.mean(rates), np.median(rates), np.min(rates), np.max(rates), np.std(rates))
def at(df, period):
    return df.loc[df.period == pd.Period(period, freq='Q')].iloc[0]
g0, g1 = at(growth, '2025Q2'), at(growth, '2026Q2')
r0, r1 = at(real, '2025Q2'), at(real, '2026Q2')
n1 = at(nominal, '2026Q2')
summary = pd.DataFrame({'2025Q2': g0[sectors].astype(float), '2026Q2': g1[sectors].astype(float)})
summary['change_pp'] = summary['2026Q2'] - summary['2025Q2']
summary['gdp_share_pct'] = n1[sectors].astype(float) / float(n1.gdp) * 100
summary['contribution_pp'] = (r1[sectors].astype(float) - r0[sectors].astype(float)) / float(r0.gdp) * 100
summary = summary.sort_values('contribution_pp', ascending=False)
print(summary.round(3).to_string())

# %% 5. Evaluation
calculated = (float(r1.gdp) / float(r0.gdp) - 1) * 100
adjustments = (float(r1.fisim - r0.fisim) + float(r1.taxes - r0.taxes)) / float(r0.gdp) * 100
reconciled = summary.contribution_pp.sum() + adjustments
print('Calculated GDP growth:', calculated, 'Official:', g1.gdp, 'Reconciled:', reconciled)
assert np.isclose(calculated, float(g1.gdp), atol=.05, rtol=0)
assert np.isclose(calculated, reconciled, atol=.01, rtol=0)
print('Validation passed')

# %% 6. Deployment: export charts and summary
summary.to_csv(OUT / 'sector_summary.csv', index_label='sector')
def save(fig, filename):
    fig.tight_layout()
    fig.savefig(OUT / filename, dpi=200, bbox_inches='tight')
    plt.close(fig)

fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(growth.period.astype(str), rates, marker='o')
ax.axhline(np.mean(rates), linestyle='--', label='Period mean')
ax.tick_params(axis='x', rotation=60)
ax.set(title='Kenya: quarterly real GDP growth', ylabel='Year-on-year growth (%)')
ax.legend()
save(fig, '01_gdp_trend.png')
q2 = growth[(growth.quarter == 2) & (growth.year >= 2022)]
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.bar(q2.year.astype(str), q2.gdp)
ax.bar_label(bars, fmt='%.1f%%', padding=3)
ax.set(title='Second-quarter real GDP growth', ylabel='Growth (%)', ylim=(0, 7))
save(fig, '02_q2_growth.png')
for col, title, unit, filename in [
    ('2026Q2', 'Sector growth, Q2 2026', 'Growth (%)', '03_sector_growth.png'),
    ('change_pp', 'Sector growth momentum', 'Percentage points', '04_momentum.png'),
    ('gdp_share_pct', 'Sector shares of nominal GDP', 'Share (%)', '05_gdp_share.png'),
    ('contribution_pp', 'Sector contributions to real GDP growth', 'Percentage points', '06_contributions.png')]:
    fig, ax = plt.subplots(figsize=(10, 7))
    s = summary[col].sort_values()
    bars = ax.barh(s.index, s.values)
    ax.bar_label(bars, fmt='%.2f', padding=3)
    ax.axvline(0, linewidth=.8)
    ax.margins(x=.18)
    ax.set(title=title, xlabel=unit)
    save(fig, filename)
fig, ax = plt.subplots(figsize=(12, 8))
ax.scatter(summary.change_pp, summary['2026Q2'], s=summary.gdp_share_pct * 65, alpha=.6)
for name, row in summary.iterrows():
    ax.annotate(name, (row.change_pp, row['2026Q2']), xytext=(5, 5), textcoords='offset points', fontsize=8)
ax.axvline(0, linestyle='--')
ax.axhline(float(g1.gdp), linestyle='--')
ax.margins(x=.25, y=.15)
ax.set(title='Sector growth and momentum, Q2 2026', xlabel='Change in growth (percentage points)', ylabel='Real growth (%)')
save(fig, '07_sector_matrix.png')
print('Outputs saved to:', OUT)

# %% 1. Business understanding and setup
