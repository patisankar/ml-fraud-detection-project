"""Fill 'Capstone Project_Final Report Template.docx' with the project's results.
Numbers in N come from data/*.csv and the executed notebook (fraud_modeling.ipynb); the few that come from
scripts/audit_checks.py and scripts/bias_variance.py are marked. Update N after re-running them."""
import copy, json, pandas as pd, docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

PROJECT = 'Fraud Triage: Ranking Mobile-Money Transactions by Fraud Risk'
DOC = docx.Document('../Capstone Project_Final Report Template.docx')
FONT, GREY = 'Source Serif 4 18pt', RGBColor(0x33, 0x33, 0x33)
fr = pd.read_csv('data/final_results_A.csv').set_index('model')
rc = pd.read_csv('data/review_capacity_A.csv'); ens = pd.read_csv('data/ensemble_comparison_A.csv')
ens.columns = ['approach', 'val_tp', 'tp', 'fn', 'fp', 'pct']
N = json.load(open('data/report_numbers.json'))   # hand-checked numbers read from notebook outputs / scripts (see build notes)

def fmt(x): return f'{int(x):,}'
def style_run(r, size=12, bold=False, italic=False):
    r.font.name = FONT; r._element.rPr.rFonts.set(qn('w:eastAsia'), FONT); r.font.size = Pt(size); r.font.color.rgb = GREY; r.bold = bold; r.italic = italic
class Cursor:
    """Insert block content after a given paragraph, in order."""
    def __init__(self, par): self.el = par._p
    def _place(self, new_el): self.el.addnext(new_el); self.el = new_el
    def para(self, text='', bold_lead=None, size=12, italic=False, indent=0.0, space_after=6, keep=False):
        p = DOC.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(space_after); p.paragraph_format.left_indent = Inches(indent)
        if keep: p.paragraph_format.keep_with_next = True
        if bold_lead: style_run(p.add_run(bold_lead), size, bold=True)
        style_run(p.add_run(text), size, italic=italic); self._place(p._p); return p
    def bullet(self, text, bold_lead=None, size=12):
        p = self.para(text, bold_lead=bold_lead, size=size, indent=0.3, space_after=3)
        p.paragraph_format.first_line_indent = Inches(-0.18); p.runs[0].text = '•  ' + p.runs[0].text; return p
    def table(self, rows, widths=None, size=9.5, header=True):
        t = DOC.add_table(rows=len(rows), cols=len(rows[0]))
        tblPr = t._tbl.tblPr; b = OxmlElement('w:tblBorders')
        for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
            x = OxmlElement(f'w:{e}'); x.set(qn('w:val'), 'single'); x.set(qn('w:sz'), '4'); x.set(qn('w:color'), 'BBBBBB'); b.append(x)
        tblPr.append(b)
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                c = t.cell(i, j); c.text = ''; p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(2)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.RIGHT
                style_run(p.add_run(str(val)), size, bold=(header and i == 0))
                if header and i == 0:
                    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:fill'), 'EEF2F7'); c._tc.get_or_add_tcPr().append(sh)
        if widths:
            for row in t.rows:
                for c, w in zip(row.cells, widths): c.width = Inches(w)
        self._place(t._tbl); self.para('', space_after=4); return t
    def image(self, path, width=6.0, caption=None):
        p = DOC.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.add_run().add_picture(path, width=Inches(width)); self._place(p._p)
        if caption: c = self.para(caption, size=9.5, italic=True); c.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ---- locate template paragraphs --------------------------------------------------------------------------------
P = DOC.paragraphs
def find(prefix): return next(p for p in DOC.paragraphs if p.text.startswith(prefix))
# title
t = P[1]; t.runs[0].text = PROJECT + ' '; [setattr(r, 'text', '') for r in t.runs[1:2]]; t.runs[1].text = 'Final Report'
def strip_instruction(par): [setattr(r, 'text', '') for r in par.runs[1:]]
items = {k: find(k) for k in ['Define the Problem Statement', 'Model Outcomes or Predictions', 'Data Acquisition', 'Data Preprocessing/Preparation', 'Modeling', 'Model Evaluation']}
qa = find('What techniques did you use'); qb = find('How did you split the data'); qc = find('Please include any necessary analysis')
for p in items.values(): strip_instruction(p)

# ---- numbers used in the text ----------------------------------------------------------------------------------
c1 = rc[rc.flagged_pct == 1.0].iloc[0]; tp1, fn1, fp1 = int(c1.frauds_caught), 4006 - int(c1.frauds_caught), int(c1.flagged_txns) - int(c1.frauds_caught)
CAVEAT = ('Read all results as exploratory observations about one simulated month. The final 15% of the data (the "test month") was inspected '
          'repeatedly while I developed the models, so it is not a clean final evaluation. The numbers may be optimistic, and the size of any '
          'optimism cannot be estimated from this evaluation.')

# ---- 1. problem statement --------------------------------------------------------------------------------------
c = Cursor(items['Define the Problem Statement'])
c.para('A fraud team cannot review every payment, and fraud is rare. I want to rank mobile-money transactions by fraud risk so a team can choose how many to review, and see what each choice buys: frauds caught, frauds missed (false negatives) and false alarms (false positives). The research question is: using only what a payment system knows when a transaction arrives, how much fraud would have been caught at a given review workload on this data, and how many false alarms would that cost?')
c.para('Challenges. Only 0.13% of transactions are fraud, so accuracy is meaningless (flagging nothing is 99.87% accurate). Missed fraud and false alarms have different costs, and PaySim contains no cost figures, so I report both counts side by side instead of choosing a winner. Fraud rates also move over time (0.08% of transactions in the training period, 0.44% in the test month), so everything is tested on a later period than it trained on.', bold_lead='')
c.para('Potential benefit. A ranking lets a team size its review queue from analyst capacity and see the trade-off before committing, instead of relying on a yes/no flag.')
c.para(CAVEAT, italic=True, size=11)

# ---- 2. outcomes -----------------------------------------------------------------------------------------------
c = Cursor(items['Model Outcomes or Predictions'])
c.para('This is supervised binary classification. The target is isFraud (1 = fraud). Each model outputs a fraud probability for every transaction; I rank transactions by that probability and treat the riskiest 0.1%, 0.5%, 1% or 2% as the review set. No unsupervised learning was used for modelling; the exploratory analysis in the separate capstone-eda project was descriptive only.')
c.para('Four algorithms were compared: Logistic Regression (linear baseline), Random Forest (bagged decision trees with random feature selection), Gradient Boosting and XGBoost (trees added sequentially to correct earlier errors). Voting and stacking ensembles of the trained models were also compared.')

# ---- 3. data acquisition ---------------------------------------------------------------------------------------
c = Cursor(items['Data Acquisition'])
c.para('Source: PaySim (Kaggle, ealaxi/paysim1), a simulated mobile-money dataset generated from aggregates of real transaction logs. It has 6,362,620 rows and 11 columns: step (one hour per step, 743 steps), type, amount, sender and receiver names, sender and receiver balances before and after the transaction, isFraud and isFlaggedFraud. There are 8,213 frauds (0.13%), all of them TRANSFER (4,097) or CASH_OUT (4,116).')
c.para('Single source. The assignment suggests several sources. I used one because I could not find another public dataset with transaction-level fraud labels and the same fields, and combining partial or synthetic alternatives would add inconsistencies. This is a limitation: PaySim is synthetic, so results show what the method does on this data, not how it would perform on real payments.')
c.para('Does the data have the potential to solve the problem? The first chart shows fraud occurs only in two transaction types, and the second shows fraud amounts are much larger (median about 441K against 75K for legitimate transactions), so type and amount carry signal.')
c.image('eda/images/transaction_type.png', 6.0, 'Figure 1. Transaction counts (log scale) and fraud rate by type.')
c.image('eda/images/transaction_amount.png', 6.0, 'Figure 2. Amount distributions by fraud label (log scale).')

# ---- 4. preprocessing ------------------------------------------------------------------------------------------
c = Cursor(qa)
c.para('I checked every column for missing values, duplicate rows and negative amounts and found none (0 missing, 0 duplicates, 0 negative), so no row was dropped or imputed. Transactions were sorted by time (step). Three groups of columns were deliberately kept out of the features: (1) balances recorded after the transaction, because they reveal the outcome (the receiver balance is unchanged after 49.8% of frauds against 0.1% of legitimate TRANSFER and CASH_OUT payments) and would not exist when a payment must be decided; (2) the dataset\'s own isFlaggedFraud rule column; and (3) sender and receiver names, which are used only to count earlier activity.', bold_lead='Missing values and inconsistencies. ')
c = Cursor(qb)
c.para('The split is chronological, not random, because a random split would let a model learn from the future. Steps 1-323 (4.46M rows, 3,643 frauds) train, steps 324-378 (980,416 rows, 564 frauds) are the validation period, and steps 379-743 (918,617 rows, 4,006 frauds) are the test month. Hyperparameter tuning used three rolling-origin folds inside the training period (train on steps up to 160, 215 and 270; validate on the next block each time), so training always precedes validation. Fitted preprocessing is limited to the scaler inside the Logistic Regression pipeline, which is fitted on training rows only.', bold_lead='Training, validation and test. ')
c.para('The test month was inspected repeatedly during development, and the validation period was also seen; see the evaluation limits in section 6.', italic=True, size=11)
c = Cursor(qc)
c.para('Amounts are log-scaled (they range from tiny to millions); transaction type is one-hot encoded; hour of day and a night flag come from step; the sender\'s and receiver\'s count of earlier transactions use only earlier rows; a merchant flag marks receivers whose ID starts with M. That is 11 features (feature set A, the realistic one). Feature set P adds six features from balances before the transaction: the two balances, the share of the sender\'s balance moved, whether the amount exactly empties the account, whether the sender balance is zero and whether the receiver account is empty. Feature set L adds balances after the transaction and exists only to show the leak; it is never used for conclusions.', bold_lead='Analysis and encoding. ')
c.para('Class imbalance is handled with class weights or scale_pos_weight on training data only. During the tuning search only, I drop 85% of legitimate rows from each fold\'s training data for speed; validation folds are never subsampled.')
c.table([['Feature set', 'Features', 'Known at decision time?'], ['A (realistic)', '11: type, log amount, hour, night, earlier-transaction counts, merchant flag', 'Yes'],
         ['P (+ prior balances)', '17: A plus six features from balances before the transaction', 'Yes, but see the balance finding'], ['L (+ later balances)', '22: P plus balances after the transaction', 'No: reveals the outcome']], [1.4, 3.3, 1.6])

# ---- 5. modeling -----------------------------------------------------------------------------------------------
c = Cursor(items['Modeling'])
c.para('Why these algorithms, in fraud terms. Logistic Regression is a points checklist: it adds or removes risk points per signal and cannot express combinations such as a large TRANSFER, at night, to an account with no history. Random Forest is a panel of independent analysts: many trees, each fitted on a bootstrap sample with random features, with predictions averaged. Gradient Boosting and XGBoost are analysts who study the misses: trees added one after another, each correcting the earlier predictions.')
c.para('Tuning. Each model got a random search (XGBoost 25 configurations, Gradient Boosting 15, Random Forest 12, Logistic Regression 8) scored on the three rolling folds. The objective was the share of fraud caught at a fixed 600 reviews a day, because that is how the results are reported. A full grid search over all 12 Logistic Regression settings found nothing materially better than the random search (21.1% against 21.0%). An earlier search used the ranking score (PR-AUC) instead; I changed the objective after seeing results, and say so in the evaluation limits.')
bp = json.load(open('data/best_params_A.json'))
def short(p): return ', '.join(f'{k}={v:g}' if isinstance(v, (int, float)) else f'{k}={v}' for k, v in p.items())
c.table([['Model', 'Selected settings (set A)']] + [[m, short(bp[m])] for m in ['XGBoost', 'Gradient Boosting', 'Random Forest', 'Logistic Regression']], [1.5, 4.8], size=8.5)
c.para('Bias and variance check. Comparing each tuned model\'s ranking score on its own training data with its cross-validation score:')
c.table([['Model', 'Training data', 'Cross-validation', 'What it shows']] + N['bias_variance'], [1.5, 1.1, 1.3, 2.4])   # from scripts/bias_variance.py
c.para('Ensembles. Bagging fits versions of a model on bootstrap samples and averages them (Random Forest is bagged trees that also randomize features; plain bagging was not run). Boosting adds members sequentially. Voting and stacking combine separate trained models and are not bagging: hard voting ranks a transaction by how many of three models place it in their own top 1%, soft voting averages scores or ranks, weighted voting uses weights chosen on the validation period, and stacking fits a small logistic model on the validation period. An ensemble combines models in the hope of a better prediction; that is an aim, not a guarantee.')

# ---- 6. evaluation ---------------------------------------------------------------------------------------------
c = Cursor(items['Model Evaluation'])
c.para('Models considered: classification only (Logistic Regression, Random Forest, Gradient Boosting, XGBoost, voting and stacking ensembles). Accuracy is not used. The evaluation counts, at a fixed review size, frauds caught (true positives), frauds missed (false negatives) and false alarms (false positives). The ranking score (PR-AUC) is a 0-to-1 measure of how well a model puts real fraud at the top of its list; it is reported alongside, not used as the headline.')
c.para(CAVEAT, italic=True, size=11)
c.para('Observed on the inspected test month, riskiest 1% (9,186 transactions, about 604 a day):', keep=True)
c.table([['Model', 'Caught (TP)', 'Missed (FN)', 'False alarms (FP)', '% caught']] + N['model_table'], [1.8, 1.1, 1.1, 1.3, 0.9])
c.para('Review size (XGBoost, the validation rule\'s pick):', keep=True)
rows = [['Review size', 'Per day', 'Caught (TP)', 'Missed (FN)', 'False alarms (FP)', '% caught']]
for _, r in rc[rc.flagged_pct.isin([0.1, 0.5, 1.0, 2.0])].iterrows():
    rows.append([f'Top {r.flagged_pct:g}%', fmt(r.per_day), fmt(r.frauds_caught), fmt(4006 - r.frauds_caught), fmt(r.flagged_txns - r.frauds_caught), f'{100*r.recall:.0f}%'])
c.table(rows, [1.2, 0.8, 1.1, 1.1, 1.4, 0.8])
c.para('Development-set evidence. Share of fraud caught at 600 reviews a day:', keep=True)
c.table([['Model', 'Cross-validation (3 time-ordered folds)', 'Validation period (steps 324-378)']] + [[m, f'{100*fr.loc[m, "cv_recall_at_budget"]:.1f}%', f'{100*fr.loc[m, "val_recall_at_budget"]:.1f}%'] for m in ['XGBoost', 'Gradient Boosting', 'Random Forest', 'Logistic Regression']], [2.0, 2.4, 2.0])
c.para('How I determined which model is best. The pre-declared rule is to pick the model with the best validation-period result, not the best test result. XGBoost came out 45.6% against 45.4% for Gradient Boosting on validation, a gap of about one fraud; that decided the selection but is not evidence of a real difference. The analysis did not establish a reliable difference between the two: cross-validation is 50.4% against 50.3% (fold noise about 2 points), the test-month ranking score favors XGBoost (0.598 against 0.591; paired bootstrap interval for the gap 0.006 to 0.015), while at the 1% review size Gradient Boosting catches 4 more frauds (2,857 against 2,853). Random Forest trails by 44 to 48 frauds at 1% and no reliable difference in frauds caught was established. Logistic Regression is far behind in cross-validation, on validation and on the test month, which is the one clear model-level result. I would treat XGBoost and Gradient Boosting as interchangeable and ship whichever is simpler to run: Gradient Boosting ships with scikit-learn, while XGBoost needed an extra system library on my machine.')
c.para('Ensembles. The tree-based approaches fall between 70.1% and 71.8% caught at the 1% review size on the same evaluation rows and budget, and the combinations are within 19 frauds of the best single model (2,876 against 2,857). In this sample the analysis did not establish a reliable gain from combining models. The voting weights and the stacking model were fitted on the validation period, so their validation scores are in-sample and are not independent evidence.', keep=True)
c.table([['Approach (test month, top 1%)', 'Caught', 'Missed', 'False alarms', '% caught']] + [[r.approach, fmt(r.tp), fmt(r.fn), fmt(r.fp), f'{r.pct:.1f}%'] for r in ens.itertuples()], [3.0, 0.8, 0.8, 1.1, 0.9], size=9)
c.image('images/tuned_pr_and_scores_A.png', 6.0, 'Figure 3. Left: score distribution of the champion model on the test month. Right: precision-recall curves of the tuned models.')
c.image('images/pr_curves.png', 6.2, 'Figure 4. Untuned baselines on three feature sets (A realistic, P with prior balances, L with later balances; L is a leak and not a result).')
c.para('The balance finding. With balances from before the transaction (set P), tree models catch all or nearly all fraud within a 1% review size. The reason is one rule: among TRANSFER and CASH_OUT, flagging transactions whose amount exactly equals the sender\'s balance flags ' + N['rule'] + ' All flagged transactions are fraud. That is consistency across periods in this dataset. I found the rule after inspecting test rows, so it was not specified in advance, and it does not prove that the simulator scripts fraud this way. A legitimate base rate of exactly zero does look unlike real customers, so set P is reported as an upper bound, not a result.')
c.para('Where the realistic model fails. ' + N['fail'])
c.para('Evaluation limits. (1) One simulated month from one source. (2) The test month was used repeatedly during development, to choose feature sets, the tuning objective and which ensembles to build, so its results may be optimistic; the size of any optimism cannot be estimated from this evaluation. (3) The validation period was also seen during development. (4) Cross-validation uses training rows only, but the objective and features were chosen after seeing test results, so it is development evidence, not independent evidence. (5) Review is assumed perfect: every flagged payment is reviewed and fraud is correctly spotted; PaySim has no review data. (6) Models were trained once and not retrained, so robustness to drift was not tested. (7) Ranking ties are broken by one deterministic rule (highest score first, then the earlier transaction), applied everywhere in the final run.')
c.para('Conclusions in three groups. Observed on this data: fraud appears only in TRANSFER and CASH_OUT; the realistic model caught ' + f'{tp1:,} of 4,006 frauds ({100*tp1/4006:.0f}%) at the 1% review size, missing {fn1:,} and raising {fp1:,} false alarms; the exact-balance rule separates fraud in all three periods. Development-set comparisons (exploratory): tree models are clearly ahead of Logistic Regression; no reliable difference was established between the tree models or from combining them. Needs fresh evaluation: performance on future or real data, whether the balance signal exists in real data, robustness over months, and the cheapest review size, which requires real costs.')
c.para('Next steps. A fresh evaluation on a new month or another dataset specified before looking at it; a cost-based review size; threshold recalibration as the fraud rate moves; and history features aimed at small-amount fraud.')
DOC.save('Capstone Project_Final Report.docx'); print('saved')
