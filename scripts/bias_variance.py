"""Train vs cross-validation vs test score for each tuned model on feature set A: a bias/variance check.
Low everywhere = underfit (high bias). High on train, much lower elsewhere = overfit (high variance)."""
import json, nbformat, numpy as np, pandas as pd
nb = nbformat.read('fraud_modeling.ipynb', 4); ns = {}
stop = next(i for i, c in enumerate(nb.cells) if c.cell_type == 'markdown' and c.source.startswith('## 3.'))
for c in nb.cells[:stop]:
    if c.cell_type == 'code': exec(c.source, ns)
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from xgboost import XGBClassifier
from sklearn.metrics import average_precision_score as ap
tr, te, A = ns['tr'], ns['te'], ns['A']; bp = json.load(open('data/best_params_A.json')); log = pd.read_csv('data/tuning_log_A.csv')
cv = log.loc[log.groupby('model').cv_recall.idxmax()].set_index('model').cv_pr_auc   # ranking score of the configuration that was selected (by fixed-budget recall)
def ints(p):
    for k in ['n_estimators','max_depth','max_iter','max_leaf_nodes','min_child_weight','min_samples_leaf']:
        if k in p and p[k] is not None: p[k] = int(p[k])
    return p
def mk(name):
    p = ints(dict(bp[name]))
    if name == 'XGBoost':
        spw = (tr.isFraud==0).sum()/tr.isFraud.sum()*p.pop('spw_frac'); return XGBClassifier(tree_method='hist', n_jobs=-1, random_state=42, scale_pos_weight=spw, eval_metric='aucpr', **p)
    if name == 'Gradient Boosting': return HistGradientBoostingClassifier(random_state=42, **p)
    if name == 'Random Forest': p.setdefault('max_depth', None); return RandomForestClassifier(n_jobs=-1, random_state=42, **p)
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, **p))
rs = np.random.RandomState(0); neg = np.where(tr.isFraud.values==0)[0]; pos = np.where(tr.isFraud.values==1)[0]
sub = np.r_[pos, rs.choice(neg, 400000, replace=False)]; w = np.r_[np.ones(len(pos)), np.full(400000, len(neg)/400000)]
rows = []
for name in ['Logistic Regression','Random Forest','Gradient Boosting','XGBoost']:
    m = mk(name).fit(tr[A], tr.isFraud)
    rows.append(dict(model=name, train=ap(tr.isFraud.values[sub], m.predict_proba(tr.iloc[sub][A])[:,1], sample_weight=w), cv=cv[name], test=ap(te.isFraud, m.predict_proba(te[A])[:,1])))
print(pd.DataFrame(rows).round(3).to_string(index=False))
