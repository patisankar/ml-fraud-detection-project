"""Re-create the data prep from fraud_modeling.ipynb (cells before the baselines section), refit the champion
model for feature sets A and P with the tuned settings saved by the notebook, and export the review-capacity
curves used by the website slider (data/curve_A.json, data/curve_P.json)."""
import json, nbformat, numpy as np
nb = nbformat.read('fraud_modeling.ipynb', 4); ns = {}
stop = next(i for i, c in enumerate(nb.cells) if c.cell_type == 'markdown' and c.source.startswith('## 3.'))
for c in nb.cells[:stop]:
    if c.cell_type == 'code': exec(c.source, ns)
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from xgboost import XGBClassifier
tr, te, A, P = ns['tr'], ns['te'], ns['A'], ns['P']; y = te.isFraud.values; N, NF = len(y), int(y.sum()); days = te.step.nunique()/24
def build(fs, name):
    p = json.load(open(f'data/best_params_{fs}.json'))[name]
    for k in ['max_iter','max_leaf_nodes','min_samples_leaf','n_estimators','max_depth']:
        if k in p and p[k] is not None: p[k] = int(p[k])
    if name == 'XGBoost':
        for k in ['min_child_weight']: p[k] = int(p[k])
        spw = (tr.isFraud==0).sum()/tr.isFraud.sum()*p.pop('spw_frac'); return XGBClassifier(tree_method='hist', n_jobs=-1, random_state=42, scale_pos_weight=spw, eval_metric='aucpr', **p)
    if name == 'Random Forest': p.setdefault('max_depth', None); return RandomForestClassifier(n_jobs=-1, random_state=42, **p)
    return HistGradientBoostingClassifier(random_state=42, **p)
for fs, feats, name in [('A', A, 'XGBoost'), ('P', P, 'Gradient Boosting')]:
    m = build(fs, name).fit(tr[feats], tr.isFraud); s = m.predict_proba(te[feats])[:, 1]
    cum = np.cumsum(y[np.lexsort((np.arange(len(s)), -s))]); pts = []
    for pct in np.round(np.arange(0.05, 5.001, 0.05), 2):
        n = int(N*pct/100); pts.append([float(pct), int(round(n/days)), int(cum[n-1]), n])
    json.dump(dict(model=name, total=N, fraud=NF, days=round(days, 1), pts=pts), open(f'data/curve_{fs}.json', 'w'))
    print(fs, name, [p for p in pts if p[0] == 1.0])
