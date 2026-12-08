"""Table 5: estimates by IMF Fiscal Monitor country group, with robustness checks.
Run from the root of the replication repository: python country_groups.py"""
import json, io, contextlib, warnings
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy import stats
warnings.filterwarnings('ignore')   # rank-deficiency notices from the year-dummy means
cells = json.load(open('Murky_Footprint_Replication.ipynb', encoding='utf-8'))['cells']
src = lambda i: ''.join(cells[i]['source'])
with contextlib.redirect_stdout(io.StringIO()):
    for i in (1, 3, 5, 9): exec(src(i))                # data, decomposition, sample, index
    exec(src(11).split('outs = {')[0])                 # fe() and stars()
    exec(src(15).split('rows=[]')[0])                  # mundlak()

ADV = "AUS AUT BEL CAN HRV CYP CZE DNK EST FIN FRA DEU GRC HKG ISL IRL ISR ITA JPN KOR LVA LTU LUX MAC MLT NLD NZL NOR PRT SGP SVK SVN ESP SWE CHE GBR USA".split()
LIDC = "BDI BEN BFA CAF CIV CMR HND KEN KGZ LAO LSO MRT MDA MOZ NIC NER NGA RWA SEN SLE SDN TJK TZA TGO ZMB ZWE".split()
rents = pd.read_csv('data/hydrocarbon_rents.csv', index_col=0).oil_gas_rents_pct_gdp   # WDI oil + gas rents, % GDP, mean 2004-2021
OIL = list(rents[rents >= 10].index); OIL5 = list(rents[rents >= 5].index)
EM = S[~S.iso.isin(ADV + LIDC)]
Y = ['lny_c', 'T_c', 'C_c', 'H_c']
cell = lambda b, se, p: f'{b:.3f}{stars(p)} ({se:.3f})'

def trend_fe(df, y):
    """Fixed effects with year effects and country-specific linear trends."""
    t = df.Time.astype(str).str[:4].astype(float).values
    Z = pd.get_dummies(df.iso).astype(float).values
    W = np.column_stack([Z, Z*(t-2013)[:, None], pd.get_dummies(df.Time, drop_first=True).astype(float).values])
    res = lambda v: v - W @ np.linalg.lstsq(W, v, rcond=None)[0]
    x, yy = res(df.FA.values), res(df[y].values); b = x@yy/(x@x)
    s = pd.Series(x*(yy-b*x), index=df.iso.values).groupby(level=0).sum(); G = len(s)
    se = np.sqrt((s**2).sum()/(x@x)**2*G/(G-1))
    return b, se, 2*stats.t.sf(abs(b/se), G-1)

rows = []
for lab, df in [('Advanced', S[S.iso.isin(ADV)]), ('Emerging and middle-income', EM),
                ('Low-income developing', S[S.iso.isin(LIDC)]),
                ('Emerging, without hydrocarbon exporters', EM[~EM.iso.isin(OIL)]),
                ('All, without hydrocarbon exporters', S[~S.iso.isin(OIL)])]:
    r = {'Sample': lab, 'Countries': df.iso.nunique(), 'N': len(df)}
    for y in Y:
        f = fe(df, y, 'FA'); r[y] = cell(f['coef'], f['se'], f['p'])
    m = mundlak(df, 'lny_c', 'FA')['deviation']
    r['between'] = cell(m.params['xbar'], m.bse['xbar'], m.pvalues['xbar'])
    rows.append(r)
for lab, df in [('All, country trends', S), ('Emerging, country trends', EM)]:
    rows.append({'Sample': lab, 'Countries': df.iso.nunique(), 'N': len(df),
                 **{y: cell(*trend_fe(df, y)) for y in Y}, 'between': ''})
t5 = pd.DataFrame(rows); t5.to_csv('output/table5.csv', index=False); print(t5.to_string(index=False))

# Descriptives used in the discussion: levels and changes in access by group
S['grp'] = np.where(S.iso.isin(ADV), 'Advanced', np.where(S.iso.isin(LIDC), 'Low-income developing', 'Emerging and middle-income'))
for g, df in S.groupby('grp'):
    df = df.sort_values('Time'); first, last = df.groupby('iso').first(), df.groupby('iso').last()
    print(g, 'within s.d. of index', round((df.FA - df.groupby('iso').FA.transform('mean')).std(), 2))
    for v in ['lnATM', 'lnBR']:
        print('  ', v, 'median first/last', round(np.exp(first[v]).median(), 1), round(np.exp(last[v]).median(), 1),
              'share falling', round((last[v] < first[v]).mean(), 2))

# Table 6: split by access level in each country's first observed year (thirds), with checks
ini = S.sort_values('Time').groupby('iso').first().FA
third = pd.qcut(ini, 3, labels=['Lowest', 'Middle', 'Highest'])
rows = []; base = {}
for lab in ['Lowest', 'Middle', 'Highest']:
    df = S[S.iso.isin(third[third == lab].index)]
    f = fe(df, 'lny_c', 'FA'); base[lab] = f
    n = fe(df[~df.iso.isin(OIL)], 'lny_c', 'FA')
    r = {'Initial access': lab, 'Countries': df.iso.nunique(), 'N': len(df)}
    for y in Y:
        g = fe(df, y, 'FA'); r[y] = cell(g['coef'], g['se'], g['p'])
    r['no_oil'] = cell(n['coef'], n['se'], n['p']); r['trends'] = cell(*trend_fe(df, 'lny_c'))
    rows.append(r)
t6 = pd.DataFrame(rows); t6.to_csv('output/table6.csv', index=False); print(t6.to_string(index=False))
for a, b in [('Lowest', 'Highest'), ('Middle', 'Highest'), ('Lowest', 'Middle')]:
    z = (base[a]['coef'] - base[b]['coef']) / np.hypot(base[a]['se'], base[b]['se'])
    print(a, 'vs', b, 'p =', round(2*stats.norm.sf(abs(z)), 3))
print(third.to_frame('t').assign(low_income=lambda x: x.index.isin(LIDC)).groupby('t').low_income.agg(['sum', 'size']))

print('Exporters (10%):', len(OIL), OIL, '| (5%):', len(OIL5), OIL5)
for cut, lst in [('10%', OIL), ('5%', OIL5)]:
    for lab, df in [('All', S), ('Emerging', EM)] + [(t, S[S.iso.isin(third[third == t].index)]) for t in ['Lowest', 'Middle', 'Highest']]:
        d_ = df[~df.iso.isin(lst)]; out = [cell(*(lambda f: (f['coef'], f['se'], f['p']))(fe(d_, y, 'FA'))) for y in Y]
        print(cut, lab, d_.iso.nunique(), len(d_), out, 'trends', cell(*trend_fe(d_, 'lny_c')))
