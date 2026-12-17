"""Figures 3 and 4 of the manuscript (missing actual observations per indicator, and the average
within-country correlation structure of the 44 candidate indicators).

Usage: python manuscript_figures_3_4.py data_validated.csv output_folder
Reading rules are the same as in 1-Forecasting_AHP_TOPSIS.ipynb: 'NA', 'null', 'N/A', 'n/a', '--' and '0'
are missing, and only actual observations (years up to 'Estimates Start After') are used.
"""
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

data_path, out = sys.argv[1], sys.argv[2].rstrip('/') + '/'
d = pd.read_csv(data_path, na_values=['NA', 'null', 'N/A', 'n/a', '--', '0'], thousands=',')
d = d[d['WEO_Subject_Code'].notna() & d['Country'].notna()]
yrs = [c for c in d.columns if str(c).isdigit() and 1980 <= int(c) <= 2024]
for c in yrs:
    d[c] = pd.to_numeric(d[c].astype(str).str.replace(',', '').str.strip(), errors='coerce')
esa = pd.to_numeric(d['Estimates Start After'], errors='coerce')
Y = np.array([int(c) for c in yrs])
order = list(dict.fromkeys(d['WEO_Subject_Code']))

# ---- Figure 3: available vs missing actual observations (up to the last actual year of each series)
avail, miss = {}, {}
for code in order:
    g = d[d.WEO_Subject_Code == code]
    a = m = 0
    for idx, row in g.iterrows():
        la = esa.loc[idx]
        la = 2024 if np.isnan(la) else la
        vals = row[yrs].values.astype(float)[Y <= min(la, 2024)]
        a += np.isfinite(vals).sum(); m += (~np.isfinite(vals)).sum()
    avail[code], miss[code] = a, m
df = pd.DataFrame({'a': avail, 'm': miss}).loc[order]
df['pct'] = df.m / (df.a + df.m) * 100
fig, ax = plt.subplots(figsize=(8.5, 10.5))
yy = np.arange(len(df))[::-1]
ax.barh(yy, df.a, color='#4c72b0', label='Available')
ax.barh(yy, df.m, left=df.a, color='#c44e52', label='Missing')
for y, (_, r) in zip(yy, df.iterrows()):
    ax.text(r.a + r.m + 60, y, f'{r.pct:.1f}%', va='center', fontsize=8)
ax.set_yticks(yy); ax.set_yticklabels(df.index, fontsize=8)
ax.set_xlabel('Number of country–year actual observations (1980–2024)')
ax.set_xlim(0, (df.a + df.m).max() * 1.12)
ax.legend(loc='upper center', bbox_to_anchor=(0.5, 1.04), ncol=2, frameon=False)
for s in ['top', 'right']:
    ax.spines[s].set_visible(False)
ax.grid(axis='x', ls=':', alpha=.5)
plt.tight_layout(); plt.savefig(out + 'MissingData.png', dpi=200); plt.close('all')

# ---- Figure 4: Pearson correlations within each country, averaged over countries
vals = d[yrs].values.astype(float)
for i, la in enumerate(esa.values):
    if np.isfinite(la):
        vals[i, Y > la] = np.nan                      # actual observations only
d[yrs] = vals
mats = []
for c, g in d.groupby('Country'):
    t = g.set_index('WEO_Subject_Code')[yrs].T.reindex(columns=order)
    if t.notna().sum().max() < 20:
        continue
    good = t.columns[(t.notna().sum() >= 20) & (t.nunique() >= 5)]
    mats.append(t[good].corr(min_periods=20).reindex(index=order, columns=order))
A = pd.DataFrame(np.nanmean(np.stack([m.values for m in mats]), axis=0), index=order, columns=order)
mask = np.triu(np.ones_like(A, dtype=bool))
annot = A.round(2).astype(str).where(A.abs() > 0.7, '')
fig, ax = plt.subplots(figsize=(16, 13))
sns.heatmap(A, mask=mask, cmap='RdBu_r', vmin=-1, vmax=1, annot=annot.values, fmt='', annot_kws={'size': 6},
            linewidths=.3, cbar_kws={'shrink': .6, 'label': 'Average within-country Pearson correlation'}, ax=ax)
ax.tick_params(labelsize=8)
plt.tight_layout(); plt.savefig(out + 'FullHeatmap.png', dpi=170)
off = A.where(~np.eye(len(A), dtype=bool)).abs().stack()
print(f'{len(mats)} countries contribute; pairs with |r| > 0.7: {int((off > 0.7).sum() / 2)} of {len(A) * (len(A) - 1) // 2}')
