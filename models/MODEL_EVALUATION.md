# FinGuard AI Model Evaluation

These results were generated from the included 10,000-row synthetic dataset.
They demonstrate the engineering workflow and are not production-bank benchmarks.

## expense_category_classifier.joblib

- Accuracy: 1.0
- Precision Weighted: 1.0
- Recall Weighted: 1.0
- F1 Weighted: 1.0

## monthly_expense_predictor.joblib

- Best Model: Random Forest Regressor
- Mae: 30509.95
- Rmse: 36870.63
- Test Months: 11

## savings_predictor.joblib

- Mae: 39558.67
- Rmse: 46014.99
- Test Months: 11

## financial_risk_classifier.joblib

- Accuracy: 1.0
- Precision Weighted: 1.0
- Recall Weighted: 1.0
- F1 Weighted: 1.0

## anomaly_detector.joblib

- Normal Acceptance Rate: 0.9936
- Known Outlier Detection Rate: 1.0
- Known Outlier Count: 138

## Model governance notes

- All training data in this package is synthetic.
- Risk and anomaly outputs are decision-support indicators, not fraud findings.
- A production deployment requires approved data, fairness testing, drift monitoring,
  independent validation, access controls, and a documented human-review process.