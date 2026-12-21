### Finding Fraud in Mobile-Money Transactions (PaySim)

#### Executive summary
A fraud team cannot review every payment, so this project ranks 6.36M simulated mobile-money transactions by fraud risk and counts what each review size would have bought. On the final month of the simulated data (918,617 transactions, 4,006 frauds), reviewing the riskiest 1% (about 600 a day) caught **71% of fraud (2,853 frauds)**, missed 1,153 (false negatives) and raised 6,333 false alarms (false positives), so 31% of what was reviewed was fraud. **These are observations about one simulated month that I inspected repeatedly while developing the models. They are not an estimate of future performance, they may be optimistic, and the size of any optimism cannot be estimated from this evaluation.** Giving the model account balances makes fraud almost trivially easy to find, which looks like an artifact of the simulator.

#### Rationale
Missed fraud is lost money. False alarms waste analyst time or block good customers. A single yes/no model hides that trade-off. A ranking lets a team pick its review size and see the cost on both sides.

#### Research Question
Using only what a payment system knows when a transaction arrives, how much fraud would have been caught at a given review workload on this data, and how many false alarms would that cost?

#### Data Sources
[PaySim on Kaggle](https://www.kaggle.com/datasets/ealaxi/paysim1): 6,362,620 simulated transactions, 8,213 fraud (0.13%), 11 columns. One synthetic source, so results show what the method does here, not how it would perform on real payments.

**Exploratory analysis:** in the "Exploratory Data Analysis" section of [FraudDetection.ipynb](https://github.com/patisankar/ml-fraud-detection-project/blob/main/FraudDetection.ipynb). Fraud appears only in TRANSFER (4,097) and CASH_OUT (4,116), and fraud amounts are much larger than legitimate ones.

![Transaction types and fraud rate](images/transaction_type.png)

**Cleaning and preparation:** no missing values, duplicates or negative amounts, so nothing was dropped or imputed. Rows were sorted by time. Balances recorded after a transaction, the dataset's own `isFlaggedFraud` column and the name columns were kept out of the features. The final data has 11 features (17 with balances from before the transaction), split by time into training (steps 1-323), validation (324-378) and test (379-743).

#### Methodology
Two notebooks. [FraudDetection.ipynb](https://github.com/patisankar/ml-fraud-detection-project/blob/main/FraudDetection.ipynb) shows how the model was chosen (features, algorithms, tuning, comparison, ensembles). [CapstoneEvaluation.ipynb](https://github.com/patisankar/ml-fraud-detection-project/blob/main/CapstoneEvaluation.ipynb) looks only at the chosen model (XGBoost, realistic features): statistics, example transactions, interpretation, failures and review capacity.
- **Features:** type, amount, hour of day, how many earlier transactions the sender and receiver had, merchant flag (11 features). A second run adds account balances from *before* the transaction (17 features). Balances *after* the transaction record the outcome and are never used.
- **Time-ordered split:** the first 70% of the month trains (steps 1–323), the next 15% is the validation period (324–378), the last 15% is the test month (379–743). Fraud is rarer early (0.08%) than in the test month (0.44%).
- **Models:** Logistic Regression, Random Forest, Gradient Boosting and XGBoost, each tuned by random search. Settings were chosen by the share of fraud caught at a fixed 600 reviews a day, using time-ordered folds inside the training period. The two-setting Logistic Regression space was also checked with a full grid search, which found nothing materially better. Ensembles (voting, stacking) were also compared.
- **Ranking ties:** one deterministic rule everywhere: highest score first, ties broken by row order (the earlier transaction wins).
- **Reporting:** at a fixed review size, frauds caught (true positives), frauds missed (false negatives) and false alarms (false positives). Accuracy is not used.

#### Results

##### 1. Observed on this data (descriptive)
Realistic setting (no balance information), riskiest 1% of the test month (9,186 transactions, 604 a day). XGBoost is shown because the notebook's validation rule picked it; see the model comparison below.

| Review size | Frauds caught | Frauds missed | False alarms | % caught |
|---|---|---|---|---|
| Top 0.1% (60 a day) | 899 | 3,107 | 19 | 22% |
| Top 0.5% (302 a day) | 2,308 | 1,698 | 2,285 | 58% |
| Top 1% (604 a day) | 2,853 | 1,153 | 6,333 | 71% |
| Top 2% (1,208 a day) | 3,312 | 694 | 15,060 | 83% |

- Counts come from a model chosen during development on a month that was inspected repeatedly, so they are observations, not estimates for future data. The per-day figures are averages: daily volume fell from about 121,000 to 18,000 over the test month, and PaySim is a quarter-scale sample.
- **Where it misses:** at the threshold chosen on the validation period it caught 22% of frauds in the smallest fifth by amount and 79% in the largest, and 47% of CASH_OUT frauds against 40% of TRANSFER frauds.
- **Thresholds against budgets:** the validation-chosen threshold caught 43.5% of fraud on the test month, while a fixed 1% review size caught 71%.
- **Over the test month:** at a fixed 604 reviews a day, the share caught in the three parts of the month was 64%, 74% and 82%. It rose because legitimate traffic fell while fraud stayed near 260 a day, so it says little about decay.
- **Post-transaction balances reveal the outcome:** the receiver's balance is unchanged after 49.8% of frauds, against 0.1% of legitimate TRANSFER and CASH_OUT payments. Excluded.
- **The balance shortcut:** among TRANSFER and CASH_OUT, flagging transactions whose amount exactly equals the sender's balance flags 3,567 transactions in the training period, 559 in validation and 3,892 in the test month, all fraud, catching 97.9%, 99.1% and 97.2% of frauds. That is consistency across periods in this dataset. I found the rule after inspecting test rows, so it was not specified in advance, and it does not prove the simulator scripts fraud this way. With balances, a Gradient Boosting model misses 0 frauds at the 1% review size with 5,180 false alarms. A legitimate base rate of exactly zero does look unlike real customers, so this is reported separately as an upper bound.

**Per-model counts at the 1% review size** (what each model would have caught, missed and falsely flagged on the test month):

![Counts per model at the 1% review size](images/confusion_top1_A.png)

##### 2. Development-set comparisons (exploratory)
The test month, validation period and cross-validation were all used while developing, and the objective and features were chosen after seeing test results, so these are development evidence, not independent evidence.

| Model (1% review, test month) | Caught | Missed | False alarms | Cross-validation: % of fraud caught at 600/day | Validation period |
|---|---|---|---|---|---|
| XGBoost | 2,853 | 1,153 | 6,333 | 50.4% | 45.6% |
| Gradient Boosting | 2,857 | 1,149 | 6,329 | 50.3% | 45.4% |
| Random Forest | 2,809 | 1,197 | 6,377 | 47.5% | 42.9% |
| Logistic Regression | 1,587 | 2,419 | 7,599 | 21.0% | 21.8% |

- **Trees against Logistic Regression:** a large gap in the same direction in cross-validation, on the validation period and on the test month.
- **Boosted trees against Random Forest:** the boosted models lead by small margins (44 to 48 frauds at the 1% review size). The analysis did not establish a reliable difference in frauds caught.
- **XGBoost against Gradient Boosting:** the analysis did not establish a reliable difference. On the validation period XGBoost is ahead by about one fraud (45.6% against 45.4%), cross-validation is 50.4% against 50.3% (fold noise about 2 points), the test-month ranking score favors XGBoost (0.598 against 0.591; paired bootstrap interval for the gap 0.006 to 0.015), while at the 1% review size Gradient Boosting catches 4 more frauds (2,857 against 2,853). The validation rule picks XGBoost; a one-fraud validation gap is not evidence of a real difference. I would treat them as interchangeable and ship whichever is simpler to run (Gradient Boosting comes with scikit-learn; XGBoost needed an extra system library on my machine).
- **Bias and variance:** training score against cross-validation score (ranking score): Logistic Regression 0.12 / 0.11 (underfits), Random Forest 0.71 / 0.30 (large gap), Gradient Boosting 0.46 / 0.40, XGBoost 0.45 / 0.42. Tuning added +0.02 to +0.04.
- **Ensembles:** an ensemble combines models in the hope of a better prediction, which is not guaranteed. Bagging fits many versions of a model on bootstrap samples and averages them; Random Forest is bagged trees that also randomize the features each split may use (plain bagging was not run). Voting and stacking combine separate trained models and are not bagging. On the same evaluation rows (the inspected test month) and the same budget (the riskiest 1%, 9,186 transactions), all approaches fall between 70.1% and 71.8% caught, within 67 frauds of each other, and the combinations are within 19 frauds of the best single model (weighted vote 2,876, soft vote on ranks 2,875, stacking 2,862, against 2,857 for Gradient Boosting). A single untuned decision tree caught 2,734 (68.2%). In this sample the analysis did not establish a reliable gain from combining models. Voting weights and the stacking model were fitted on the validation period, so their validation scores are in-sample.

##### 3. Claims that need fresh evaluation
- How much fraud this approach would catch on future data or on real transactions.
- Whether the balance signal exists in real data.
- Whether performance holds up over months without retraining.
- Whether any ensemble helps beyond this sample.
- The review size that is cheapest, which needs real costs.

![Where the model succeeds and fails](images/tuned_pr_and_scores_A.png)

**What drives the chosen model** (from the final-model evaluation notebook): overall feature importance, and what pushed three example transactions up or down.

![Feature importance](images/feature_importance_A.png)

![Why three example transactions scored as they did](images/local_contributions_A.png)

#### What a team could do with this
These are suggestions drawn from one simulated month, not tested policy.
- **Set the review size from analyst capacity first.** On the inspected test month, reviewing the riskiest 1% (about 600 payments a day) caught 71% of fraud with 6,333 false alarms; doubling to 2% caught 83% but added 8,727 more false alarms. Pick the point where the extra reviews no longer pay for themselves, which needs real cost figures.
- **Look at the exact-balance pattern.** Where a TRANSFER or CASH_OUT empties the sender's account exactly, every such case in this data was fraud. Check whether real data shows the same pattern before relying on it.
- **Watch the fraud rate over time.** Fraud was 0.08% of transactions in training and 0.44% in the test month, and the share caught at a fixed daily budget moved from 64% to 82% within the test month. Re-check the review size as volumes change.
- **Do not pick a model on small differences.** XGBoost and Gradient Boosting were not reliably different here; choose whichever is easier to run and maintain.

#### Evaluation limits
- One simulated month from one source; no device, location or customer-history signals.
- The test month was used repeatedly during development (feature sets, tuning objective, which ensembles to build). Its results may be optimistic, and the size of any optimism cannot be estimated from this evaluation.
- The validation period was also seen during development.
- Cross-validation uses training rows only, but the objective and features were chosen after seeing test results.
- Review is assumed perfect: every flagged payment is reviewed and fraud is correctly spotted. PaySim has no review data.
- Models were trained once and not retrained, so robustness to drift was not tested.

#### Next steps
- A fresh evaluation on a new month or a different dataset, specified before looking at it.
- Choose the review size from real costs (analyst hour against fraud loss).
- Recalibrate the alert threshold as the fraud rate moves.
- Add history features aimed at small-amount fraud (velocity, sender-receiver history).

#### Outline of project

- [Notebook 1, model selection: features, models, tuning, ensembles](https://github.com/patisankar/ml-fraud-detection-project/blob/main/FraudDetection.ipynb)
- [Notebook 2, final model evaluation: the chosen model only](https://github.com/patisankar/ml-fraud-detection-project/blob/main/CapstoneEvaluation.ipynb)
- [GitHub repository](https://github.com/patisankar/ml-fraud-detection-project)
