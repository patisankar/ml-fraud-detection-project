## Capstone: PaySim Fraud Patterns

## Summary

This project examines fraud patterns in PaySim, a synthetic mobile-money transaction dataset, including data quality, fraud prevalence, transaction types, amounts, and time patterns.

This public-data capstone reports descriptive findings only. It does not claim that observed associations are causal or that they generalize to real payment traffic.

## 1. Problem Statement

**Research question:** How do simulated fraudulent transactions differ from legitimate transactions in PaySim by transaction type, amount, and time, and what limitations should be considered when interpreting those patterns?

## 2. Dataset Background and History (PaySim)

Real mobile-money transaction data is rarely public because it is private. PaySim addresses this gap by generating synthetic transactions and simulated fraudulent behavior from aggregated information about real mobile-money activity.

Lopez-Rojas, Elmir, and Axelsson introduced the simulator in the 2016 paper [*PaySim: A financial mobile money simulator for fraud detection*](https://hdl.handle.net/11250/3711275). According to the [Kaggle dataset description](https://www.kaggle.com/datasets/ealaxi/paysim1), PaySim is based on a sample of one month of transaction logs from a mobile-money service in an African country. The Kaggle dataset is scaled down to one quarter of the original dataset.

The dataset description states that one `step` represents one hour and describes a 744-step, one-month simulation. In the file analyzed here, the observed steps are **1 through 743** (743 distinct hourly steps, approximately 31 days). The file contains five transaction types: `CASH_IN`, `CASH_OUT`, `DEBIT`, `PAYMENT`, and `TRANSFER`.

## 3. Data Acquisition

Primary source: the Kaggle PaySim dataset with columns step, type, amount, nameOrig, oldbalanceOrg, newbalanceOrig, nameDest, oldbalanceDest, newbalanceDest, isFraud, isFlaggedFraud.

The analysis checks missing values, duplicate rows, invalid amounts, class imbalance, distributions, and associations with the fraud label. Sender and receiver identifiers are inspected as identifiers, not treated as predictive features.

The dataset does not contain merchant, device, location, IP, authorization, decline, dispute, or chargeback fields. Findings from this synthetic data should not be generalized to real payment traffic.

## 4. Method

- Validate the schema, types, missing values, duplicates, and basic amount constraints.
- Quantify fraud prevalence and class imbalance.
- Compare transaction volume and observed fraud rate across transaction types.
- Compare amount distributions for legitimate and fraudulent transactions.
- Examine amount quartiles and potential outliers without removing transactions.
- Explore the relationship between transaction amount and simulation time using a sampled scatter plot.
- Explore hourly and daily patterns using `step`.
- Describe the rule-based `isFlaggedFraud` field without treating it as the fraud label or evaluating it as a detector.
- Examine balance fields as part of understanding the simulated data generation and its limitations.
- Compare fraud prevalence across chronological portions of the simulation and report any observed differences cautiously.

## 5. Findings

- The dataset contains 6,362,620 transactions and 8,213 fraud cases (0.1291%).
- Fraud occurs only in `TRANSFER` and `CASH_OUT` transactions.
- `TRANSFER` has the highest observed fraud rate (0.7688%); `CASH_OUT` is 0.1840%.
- Fraud transactions have substantially higher median amounts than legitimate transactions.
- There are no missing values or duplicate rows; no negative amounts were observed.
- Sender IDs are nearly unique, limiting the descriptive value of sender identity.
- The rule-based `isFlaggedFraud` field is set for 16 transactions. The dataset description associates the rule with transfers above 200,000, but 409,110 transfers exceed that amount in this file, so the threshold alone does not explain the observed flags.
- Balance fields show patterns consistent with the simulated fraud mechanism and should be interpreted as simulation artifacts.
- Fraud prevalence differs between earlier and later portions of the simulation. This indicates a difference within PaySim, not proven real-world temporal drift.

### Visual evidence

These plots describe the full PaySim dataset unless noted otherwise. They show associations, not causes; data-quality checks and exact counts are in the notebook's tables.

#### Transaction type and fraud

Fraud makes up only a small fraction of transactions, so a count alone could hide where it is concentrated. The first chart uses a logarithmic scale to make both labels visible; the second shows fraud as a percentage of each transaction type.

All observed fraud occurs in `TRANSFER` (4,097 of 532,909; 0.7688%) and `CASH_OUT` (4,116 of 2,237,500; 0.1840%). Their fraud counts are similar, but the rates differ because their total volumes differ. This is a pattern in PaySim, not necessarily in real payment traffic.

![Transaction counts and fraud rates by type](images/transaction_type.png)

#### Transaction amount distributions

Transaction amounts are heavily skewed, making typical values difficult to see on the original scale. A `log(1 + amount)` transformation makes the distributions easier to compare. The histogram normalizes each class separately so that the rare fraud cases remain visible, while the boxplot summarizes their medians and spread.

The median amount is 441,423.44 for fraud and 74,684.72 for legitimate transactions, in the dataset's original amount units. The distributions still overlap, so a large amount alone does not establish fraud.

![Transaction amount distributions by fraud label](images/transaction_amount.png)

#### Amount outliers

The boxplot also highlights values that fall unusually far from the middle of each distribution. To examine outliers in the original amount units, the notebook calculates the interquartile range (IQR = Q3 − Q1) separately for each label. Amounts below Q1 − 1.5 × IQR or above Q3 + 1.5 × IQR are marked as potential outliers.

For legitimate transactions, the upper fence is approximately 500,859 and 335,347 of 6,354,407 amounts (5.28%) fall outside the fences. For fraud, the upper fence is approximately 3.60 million and 998 of 8,213 amounts (12.15%) fall outside. Both lower fences are negative, while the observed amounts are nonnegative. The chart's boxplot applies the IQR rule to **log-transformed** amounts, so its points do not necessarily match these original-scale counts. An outlier is not automatically an error or fraud, and no transactions were removed.

#### Transaction amount over time

The scatter plot pairs each transaction's simulation step with its amount, using `log(1 + amount)` to make the wide range easier to see. Showing all 6.36 million points would obscure the pattern, so it displays a fixed-seed sample of 20,000 legitimate transactions and all 8,213 fraud transactions.

The plotted fraud amounts tend to be higher, although the groups overlap across the simulation. Fraud is deliberately overrepresented in this sample, so the relative number or density of points must not be used to estimate fraud prevalence.

![Sampled transaction amounts over simulation time by fraud label](images/amount_over_time_scatter.png)

#### Hourly transaction patterns

Fraud rates can change with the volume of ordinary activity. To see both sides, the charts compare counts by label with the fraud rate for each `step % 24` hour. The count axis is logarithmic so the highly imbalanced classes can be viewed together.

The observed fraud rate is highest around hours 4 and 5, when legitimate transaction volume is low. Because the rate depends on both fraud counts and total volume, this synthetic pattern is not evidence that real transactions at those hours are riskier.

![Transaction counts and fraud rates by hour](images/hourly_patterns.png)

#### Transaction type, amount, and time together

Looking at one characteristic at a time may conceal combinations with different fraud rates. The heatmaps therefore compare amount ranges and six-hour intervals separately for `TRANSFER` and `CASH_OUT`, the only types with observed fraud. Each cell shows the fraud percentage and fraud cases / total transactions.

For example, among `CASH_OUT` transactions of at least 1 million during hours 00-05, 339 of 339 are labeled fraud. This describes the synthetic dataset, not a general rule. Amount ranges include the lower bound and exclude the upper bound; blank cells mean no transactions. Rates based on small groups can be unstable.

![Fraud rates by transaction type, amount range and hour, with fraud and total counts](images/fraud_type_amount_hour_heatmap.png)

#### Fraud prevalence across simulation periods

An overall fraud rate can also conceal differences over the course of the simulation. The chart compares earlier and later transactions, showing both rates and the counts behind them. Its boundary is the 80th percentile of transaction `step` values, not 80% of simulation hours.

Before step 355, the rate is 0.0780% (3,955 / 5,069,097); at or after step 355 it is 0.3292% (4,258 / 1,293,523). This difference may reflect the synthetic data-generation process and does not establish real-world temporal drift.

![Fraud rates before and after the simulation step cutoff](images/fraud_by_period.png)

#### Numeric associations with the fraud label

To summarize how individual numeric variables move with the fraud label, the chart uses Spearman correlation. This rank-based measure does not assume a linear relationship. Positive and negative values show direction; a value near zero indicates little monotonic association, but does not rule out more complex relationships.

The `TRANSFER` indicator has the largest positive correlation among the variables shown (about 0.054), although all coefficients are small. `amount` and `log(1 + amount)` have the same rank-based correlation because the transformation preserves ordering. These are descriptive associations, not feature importance, causal effects, or measures of predictive performance.

The chart compares each variable with `isFraud`, not with every other feature. Account identifiers are excluded, and balance fields require caution because they reflect simulation behavior.

![Spearman associations with the fraud label](images/fraud_correlations.png)

## 6. Limitations

- PaySim is synthetic and cannot establish how any fraud policy would perform on real transactions.
- The dataset lacks important real-world signals such as device, location, merchant, and customer history.
- The [dataset description](https://www.kaggle.com/datasets/ealaxi/paysim1) states that transactions detected as fraud are cancelled and cautions against using balance columns for fraud detection; their values may reflect the simulation outcome.
- Severe class imbalance can hide fraud patterns in raw counts; interpret rates together with their denominators.
- The analysis identifies associations and distributions, not causal relationships.

## Notebooks

- [PaySim analysis notebook](./fraud_eda.ipynb)
