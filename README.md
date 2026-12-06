## Capstone Assignment

## Summary

This project builds a supervised binary-classification model that predicts whether a digital payment (mobile-money) transaction is legitimate or fraudulent. It uses step, type, amount, and engineered behavioral features. The model outputs a fraud label (0 or 1) and a fraud probability.

The work covers data acquisition, cleaning, EDA, feature engineering, class-imbalance handling, and a comparison of Logistic Regression, Random Forest, and XGBoost. Models are evaluated with precision, recall, F1-score, PR-AUC, ROC-AUC, and confusion matrices. This is a public-data capstone that demonstrates foundational payment-fraud modeling.

# Problem Statement: Detecting Fraud in Mobile-Money Transactions

## Business decision

A payment-operations manager could use this analysis to decide whether a model should help prioritize transactions for human review, and whether it detects more fraud than the current rule without creating more false alerts. Because PaySim is synthetic, the results can inform whether a real-data pilot is worthwhile, but they cannot establish production performance; that requires validation on real transactions.

## Research question

Can machine-learning models detect more fraudulent mobile-money transactions than PaySim's rule-based flag at the same false-positive rate, using transaction amount, type, timing, and past transaction behavior?

## Expected data source and structure

I plan to use the [PaySim dataset on Kaggle](https://www.kaggle.com/datasets/ealaxi/paysim1).

- **Rows:** Each row represents one mobile-money transaction. The target label is `isFraud`.
- **Model inputs:** Transaction type, amount, time step, and recipient-history features such as transaction frequency, calculated from past transactions. I will use account identifiers only to construct history features, then remove the raw identifiers. Balance fields will be excluded to avoid using information that could reveal the simulated outcome.
- **Rule comparison and limitations:** `isFlaggedFraud` will be excluded from model inputs but used separately as the rule-based baseline. PaySim is synthetic and does not include real-world signals such as device, location, or merchant information.

## Techniques

1. **Prepare the data:** Check data quality, use a chronological training/validation/test split, and account for rare fraud cases with class weights. Any resampling will be applied to training data only.
2. **Construct historical features:** Sort transactions by time and calculate recipient history using only transactions from strictly earlier time steps. I will not use transactions from the same or a later step to construct a feature.
3. **Compare models:** Train Logistic Regression, Random Forest, and XGBoost using the selected transaction and historical features.
4. **Evaluate on later transactions:** Select the model threshold using validation data to match the rule's false-positive rate where feasible, then evaluate on a later, held-out time period. The primary measure will be fraud recall at that matched false-positive rate; I will also report precision, PR-AUC, and alert counts.

## Expected results

I will test whether any candidate model detects a larger share of fraud than the rule at a comparable false-positive rate on later transactions. I will report the measured recall, precision, PR-AUC, and number of alerts for each approach, without assuming in advance that a model will perform better.

## Why this question matters

Payment-operations managers need to protect customers from fraud while avoiding unnecessary interruptions to legitimate payments. This comparison gives them evidence for a specific choice: whether a model could help prioritize transactions for human review and detect more fraud without increasing the false-alert rate compared with the existing rule. It will not recommend automatically declining payments. Since the data is synthetic, the findings can help decide whether to test the approach further, but a real-data pilot is needed before making operational decisions.

## Data Sources and Plan

**Data sources:**

- PaySim: [kaggle.com/datasets/ealaxi/paysim1](https://www.kaggle.com/datasets/ealaxi/paysim1)
- Online Payments Fraud Detection Dataset: [kaggle.com/datasets/youssefdessouky/online-payments-fraud-detection-dataset](https://www.kaggle.com/datasets/youssefdessouky/online-payments-fraud-detection-dataset)

**Plan:**

1. Balance the data (class weights, or resampling on the training set only).
2. Explore correlation between features.
3. Try different models and keep the one with the best score.
