"""Audit checks: (1) are 'old' balances genuinely prior state, (2) do 'new' balances reveal the label, (3) how much of the result is one rule,
(4) does performance degrade across the test period."""
import json, nbformat, numpy as np, pandas as pd
nb = nbformat.read('fraud_modeling.ipynb', 4); ns = {}
stop = next(i for i, c in enumerate(nb.cells) if c.cell_type == 'markdown' and c.source.startswith('## 3.'))
for c in nb.cells[:stop]:
    if c.cell_type == 'code': exec(c.source, ns)
df, tr, te, A = ns['df'], ns['tr'], ns['te'], ns['A']
print('STEP RANGE test:', te.step.min(), te.step.max(), '| hours', te.step.nunique(), '| days', round(te.step.nunique()/24, 1), '| top1% =', int(len(te)*0.01), '=> per day', round(len(te)*0.01/(te.step.nunique()/24)))
# (1) is oldbalanceDest the previous newbalanceDest of the same account? (receivers with >=2 transactions, customer accounts only)
d = df[df.nameDest.str.startswith('C')].sort_values(['nameDest','step'], kind='stable')
d['prev_new'] = d.groupby('nameDest').newbalanceDest.shift(1); m = d.dropna(subset=['prev_new'])
print('(1) receiver accounts with an earlier transaction:', len(m), '| oldbalanceDest == previous newbalanceDest:', round((np.isclose(m.oldbalanceDest, m.prev_new)).mean()*100, 1), '%')
# (2) do post-transaction balances differ by label?
for lab, nm in [(0,'legit'),(1,'fraud')]:
    x = df[(df.isFraud==lab) & df.type.isin(['TRANSFER','CASH_OUT'])]
    print(f'(2) {nm} TRANSFER/CASH_OUT: newbalanceDest unchanged (== old) {round((x.newbalanceDest==x.oldbalanceDest).mean()*100,1)}% | newbalanceOrig == 0 {round((x.newbalanceOrig==0).mean()*100,1)}%')
# (3) single rule: TRANSFER/CASH_OUT that empties the sender balance
rule = df.type.isin(['TRANSFER','CASH_OUT']) & (df.drains == 1)
t = df.loc[te.index]; r = rule.loc[te.index]; tp = int((r & (t.isFraud==1)).sum()); fp = int((r & (t.isFraud==0)).sum()); fn = int(((~r) & (t.isFraud==1)).sum())
print(f'(3) one rule (TRANSFER/CASH_OUT that empties sender) on test: flagged {int(r.sum()):,} | TP {tp} | FN {fn} | FP {fp:,} | precision {tp/max(tp+fp,1):.2%} | recall {tp/(tp+fn):.2%}')
# (4) degradation: refit tuned Gradient Boosting on A, top-1% within each third of the test period
from xgboost import XGBClassifier
p = json.load(open('data/best_params_A.json'))['XGBoost']
for k in ['n_estimators','max_depth','min_child_weight']: p[k] = int(p[k])
spw = (tr.isFraud==0).sum()/tr.isFraud.sum()*p.pop('spw_frac')
m = XGBClassifier(tree_method='hist', n_jobs=-1, random_state=42, scale_pos_weight=spw, eval_metric='aucpr', **p).fit(tr[A], tr.isFraud); te = te.assign(s=m.predict_proba(te[A])[:,1])
te['period'] = pd.cut(te.step, [378, 500, 620, 743], labels=['379-500','501-620','621-743'])
for per, g in te.groupby('period', observed=True):
    k = int(len(g)*0.01); top = g.nlargest(k, 's'); print(f'(4) steps {per}: {len(g):,} tx, {int(g.isFraud.sum())} fraud ({100*g.isFraud.mean():.2f}%) | top 1% ({k:,}): caught {int(top.isFraud.sum())} = {top.isFraud.sum()/g.isFraud.sum():.1%} | precision {top.isFraud.mean():.1%}')

# (5) what rule explains P-set performance? candidates on the test period
t = df.loc[te.index]; tc = t.type.isin(['TRANSFER','CASH_OUT'])
def rep(name, mask):
    tp = int((mask & (t.isFraud==1)).sum()); fp = int((mask & (t.isFraud==0)).sum()); fn = int(((~mask) & (t.isFraud==1)).sum())
    print(f'(5) {name}: flagged {int(mask.sum()):,} | TP {tp} | FN {fn} | FP {fp:,} | precision {tp/max(tp+fp,1):.1%} | recall {tp/(tp+fn):.1%}')
full = (t.oldbalanceOrg > 0) & ((t.amount - t.oldbalanceOrg).abs() < 0.005)
rep('TRANSFER/CASH_OUT, amount == sender balance exactly', tc & full)
rep('... and receiver account empty before', tc & full & (t.oldbalanceDest == 0))
rep('... and receiver balance unchanged after (outcome leak)', tc & full & (t.newbalanceDest == t.oldbalanceDest))
print('   among TRANSFER/CASH_OUT in test: share that exactly empty the sender -> fraud', round(100*(tc & full & (t.isFraud==1)).sum()/(tc & (t.isFraud==1)).sum(),1), '% | legit', round(100*(tc & full & (t.isFraud==0)).sum()/(tc & (t.isFraud==0)).sum(),2), '%')
# (6) degradation at an equal absolute daily budget (604 reviews/day), Gradient Boosting, feature set A
for per, g in te.groupby('period', observed=True):
    days = g.step.nunique()/24; k = int(604*days); top = g.nlargest(k, 's')
    print(f'(6) steps {per}: {days:.1f} days, volume {len(g)/days:,.0f}/day, fraud {g.isFraud.sum()/days:,.0f}/day | budget 604/day = {k:,} reviews: caught {top.isFraud.sum()/g.isFraud.sum():.1%} | precision {top.isFraud.mean():.1%}')
