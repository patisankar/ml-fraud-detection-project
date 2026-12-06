## Capstone project

### **Mobile-Money Fraud Detection**

#### **1. Overview of the Question**

**Can machine-learning models detect more fraudulent mobile-money transactions than PaySim's `isFlaggedFraud` rule at the same false-positive rate, using transaction amount, type, timing, and transaction history while excluding data that could reveal the fraud outcome?**

A payment-operations manager could use this analysis to decide whether machine-learning models should prioritize transactions for human review. The decision is whether a model detects more fraud than the existing rule at a comparable false-positive rate.

PaySim is synthetic, so the results can support a decision to run a real-data pilot, but they cannot establish production performance. The analysis will not recommend automatically declining transactions.

#### **2. Type of Data to Be Used**

I plan to use the [PaySim dataset on Kaggle](https://www.kaggle.com/datasets/ealaxi/paysim1).

- **Rows and target:** Each row represents one mobile-money transaction. `isFraud` is the target, and `isFlaggedFraud` is reserved as a rule-based baseline rather than a model input.
- **Model inputs:** Transaction amount, transaction type, time step, and sender- or recipient-history features constructed from strictly earlier transactions.
- **Excluded fields:** Raw account identifiers, balance fields, and any fields that would give the model direct or indirect access to the target or rule outcome.
- **Limitations:** PaySim is synthetic and does not contain real-world signals such as device, location, network, or merchant information.

#### **3. Techniques**

**Exploratory Data Analysis and Visualization:** Descriptive statistics and charts will examine fraud prevalence, transaction amounts, types, and timing. Comparing fraudulent and legitimate transactions may reveal patterns worth investigating and expose data-quality issues before modeling.

**Historical Feature Engineering:** Features such as prior transaction frequency and time since an account's last transaction will help describe past behavior. They will use only strictly earlier time steps, so the model cannot learn from same-step or future activity that may not be available when a transaction is reviewed.

**Class-Imbalance Handling:** Because fraud is rare, class weights or training-only resampling will give fraud cases more attention during training. Validation and test data will remain unchanged so that evaluation reflects the fraud prevalence in each later period.

**Logistic Regression:** This model provides an interpretable starting point and estimates a fraud probability for each transaction. It will help assess whether a relatively simple combination of transaction and historical features can improve on the rule.

**Random Forest and XGBoost:** These tree-based models can capture more complex relationships, such as a transaction amount being unusual in combination with an account's recent activity. Comparing them with Logistic Regression will show whether that added complexity improves detection in this dataset.

**Hyperparameter Tuning:** Randomized search will compare settings such as regularization strength for Logistic Regression and maximum tree depth for Random Forest and XGBoost. Comparing training and validation performance will help identify overfitting or underfitting; tuning can help balance them but cannot guarantee either is eliminated.

**Evaluation and Validation:** Training, validation, and test data will be ordered by time to assess performance on later transactions. On validation data, model settings and a decision threshold will be selected, aiming to match the `isFlaggedFraud` rule's false-positive rate when feasible. The untouched test period will then show how well the comparison holds: I will report recall and the actual false-positive rate for both model and rule, alongside precision, PR-AUC, ROC-AUC, a confusion matrix, and alert count.

#### **4. Expected Results**

The analysis is expected to produce four practical outputs:

1. **A fraud-pattern summary:** Charts showing how fraud in PaySim varies by transaction type, amount, and time.
2. **Trained fraud-detection models:** Models that assign a fraud-risk score to each transaction for comparison with the existing rule.
3. **A model-versus-rule comparison:** A table showing how much fraud each approach detects and how often it flags legitimate transactions on later data. It will also include precision, PR-AUC, ROC-AUC, and a confusion matrix.
4. **A review-workload estimate:** The number and share of transactions each approach flags, helping managers judge how many cases would need attention.

The results may show that a model detects more fraud at a comparable false-positive rate, or that it does not. I will report the actual results rather than assume an improvement.

#### **5. Why This Question Is Important**

Payment teams need to find fraudulent transactions without overwhelming reviewers or unnecessarily inconveniencing legitimate customers. A rule can be straightforward to apply, but it may miss patterns that a model could identify from transaction details and past activity.

If a model catches more fraud while flagging legitimate transactions at a comparable rate, managers would have evidence to consider a real-data pilot. If it does not, the existing rule remains a useful baseline. Either way, the comparison and alert counts make the trade-off easier to understand.

Because PaySim is synthetic, the results cannot prove that a model will work in a real payment system. Any pilot would need validation on real transactions before operational use; this project does not propose automatically declining payments.
