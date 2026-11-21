## Capstone Assignment

## Summary

This project builds a supervised binary-classification model that predicts whether a digital payment (mobile-money) transaction is legitimate or fraudulent. It uses step, type, amount, and engineered behavioral features. The model outputs a fraud label (0 or 1) and a fraud probability.

The work covers data acquisition, cleaning, EDA, feature engineering, class-imbalance handling, and a comparison of Logistic Regression, Random Forest, and XGBoost. Models are evaluated with precision, recall, F1-score, PR-AUC, ROC-AUC, and confusion matrices. This is a public-data capstone that demonstrates foundational payment-fraud modeling.

## 1. Problem Statement

Payment teams must decide whether a transaction should be approved, reviewed, or declined, while minimizing fraud loss, false declines, and review costs. This project uses transaction type, amount, timing, and engineered behavioral features to predict fraudulent transactions and support safer payment decisions.

Main challenges: severe class imbalance, unusual transaction behavior, limited production features, and the cost of incorrect predictions. Expected benefits: earlier fraud detection, reduced financial loss, fewer legitimate declines, and better operational decisions.

## 2. Dataset Background and History (PaySim)

- Real mobile-money fraud data is rarely public because it is confidential and privacy-restricted. PaySim was created to fill that gap.
- PaySim was introduced in 2016 by Edgar Lopez-Rojas, Ahmad Elmir, and Stefan Axelsson in the paper "PaySim: A financial mobile money simulator for fraud detection".
- It is an agent-based simulator calibrated on aggregated statistics from a month of transaction logs of a real mobile-money service in an African country. It generates synthetic transactions, with no real customer data, and injects fraudulent behavior through simulated fraud agents.
- The Kaggle version is scaled down to 1/4 of the original simulation. It covers 30 days, where each step is one hour (744 steps), with about 6.36 million transactions. About 8,000 (roughly 0.13%) are fraud.
- Transaction types: CASH_IN, CASH_OUT, DEBIT, PAYMENT, TRANSFER.
- Fraud occurs only in TRANSFER and CASH_OUT. The pattern is an account takeover, a transfer of funds to another account, then a cash-out.
- `isFlaggedFraud` is a rule-based flag for transfers above 200,000. It is a rules baseline to compare against, not a feature.
- Limitations: the data is synthetic, has no device, IP, location, or merchant attributes, and results will look better than on production data.
- Important: fraudulent transactions are cancelled in the simulation, so the balance columns (oldbalanceOrg, newbalanceOrig, oldbalanceDest, newbalanceDest) must not be used as features for fraud detection. They leak the label.

## 3. Model Outcomes or Predictions

- Supervised learning, binary classification (not regression). Target `isFraud`: 0 = legitimate, 1 = fraudulent.
- Output: a fraud class and/or fraud probability per transaction.
- Inputs: transaction type, amount, time, and engineered behavioral features (no balance columns).
- Candidate models: Logistic Regression, Random Forest, XGBoost. Unsupervised anomaly detection (for example Isolation Forest) may be explored as an extra comparison.

## 4. Data Acquisition

Primary source: the Kaggle PaySim dataset with columns step, type, amount, nameOrig, oldbalanceOrg, newbalanceOrig, nameDest, oldbalanceDest, newbalanceDest, isFraud, isFlaggedFraud. The four balance columns and isFlaggedFraud will not be used as features.

Derived features:

- Transaction type and amount, including amount relative to the sender typical amount.
- Receiver transaction frequency. Sender IDs are almost all unique, so sender frequency and history carry little signal.
- Time-based features from step (for example hour of day).

Not available in the dataset: merchant, device, location, IP, authorization, decline, dispute, and chargeback fields. They will be omitted and listed as future work.

Checks during acquisition: missing values, duplicates, invalid balances, outliers, class imbalance, privacy, and data leakage. Sender and receiver IDs are turned into behavioral features and the raw IDs are dropped.

## 5. Data Preprocessing and Preparation

- Check missing values; fill numeric gaps with the median and categorical gaps with the mode, if needed.
- Remove duplicates and fix data types.
- Check for invalid values, such as negative amounts.
- One-hot encode `type`.
- Convert nameOrig and nameDest to frequency or behavioral features, then drop the raw IDs.
- Review outliers and imbalance without deleting valid fraud transactions.
- Split 80/20 with a stratified split and `random_state=42`. Add a time-based split (using step) as a robustness check.
- Learn preprocessing statistics from the training set only, to prevent leakage.
- Exclude `isFlaggedFraud` and any feature that uses information only known after the transaction.

```python
from sklearn.model_selection import train_test_split

X = df.drop(columns=["isFraud"])
y = df["isFraud"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=42
)
```

## 6. Modeling

- Logistic Regression: simple, fast, interpretable baseline.
- Random Forest: captures nonlinear relationships and interactions among transaction features.
- XGBoost: primary candidate for tabular fraud data; handles complex patterns and imbalance.
- Imbalance handling: class weights (`class_weight`, `scale_pos_weight`). If SMOTE or undersampling is used, apply it to the training set only.
- Accuracy is not the primary metric because fraud is a small minority.

## 7. Model Evaluation

- Precision: share of flagged transactions that are actually fraud.
- Recall: share of fraud that is detected.
- F1-score: balance between precision and recall.
- PR-AUC: most informative for imbalanced fraud data.
- ROC-AUC: ranking ability across thresholds.
- Confusion matrix: true/false positives and negatives.

All three models are compared on the same stratified test set, and also against the `isFlaggedFraud` rules baseline. XGBoost is expected to be strongest, but the final model and decision threshold will be chosen from measured PR-AUC, recall, precision, error costs, interpretability, and inference efficiency. Actual values will come from the completed notebook.

## 9. Data Sources and Plan

**Data sources:**

- PaySim: [kaggle.com/datasets/ealaxi/paysim1](https://www.kaggle.com/datasets/ealaxi/paysim1)
- Online Payments Fraud Detection Dataset: [kaggle.com/datasets/youssefdessouky/online-payments-fraud-detection-dataset](https://www.kaggle.com/datasets/youssefdessouky/online-payments-fraud-detection-dataset)

**Plan:**

1. Balance the data (class weights, or resampling on the training set only).
2. Explore correlation between features.
3. Try different models and keep the one with the best score.
