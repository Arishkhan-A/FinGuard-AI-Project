"""Train and evaluate FinGuard's five bundled demonstration models.

The script uses the included 10,000-row synthetic transaction dataset. The
artifacts are intended for a product demonstration and reproducible academic
review; they are not bank-production models or fraud decisions.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier, RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "datasets" / "FinGuard_Transactions_10000.csv"
MODEL_DIR = ROOT / "models"
MODEL_DIR.mkdir(exist_ok=True)
RANDOM_STATE = 42


def rmse(y_true, y_pred) -> float:
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def classification_metrics(y_true, prediction) -> dict[str, float]:
    return {
        "accuracy": round(float(accuracy_score(y_true, prediction)), 4),
        "precision_weighted": round(
            float(precision_score(y_true, prediction, average="weighted", zero_division=0)),
            4,
        ),
        "recall_weighted": round(
            float(recall_score(y_true, prediction, average="weighted", zero_division=0)),
            4,
        ),
        "f1_weighted": round(
            float(f1_score(y_true, prediction, average="weighted", zero_division=0)),
            4,
        ),
    }


def main() -> int:
    if not DATASET.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET}")

    frame = pd.read_csv(DATASET)
    frame["transaction_date"] = pd.to_datetime(frame["transaction_date"], errors="coerce")
    frame["amount"] = pd.to_numeric(frame["amount"], errors="coerce")
    frame = frame.dropna(subset=["transaction_date", "amount", "description", "category"])
    frame["description"] = frame["description"].astype(str).str.strip()
    frame["merchant"] = frame["merchant"].fillna("").astype(str).str.strip()
    frame["text"] = frame["description"] + " " + frame["merchant"]

    now = datetime.now(timezone.utc).isoformat()
    metadata: dict[str, dict] = {}
    evaluation: dict[str, dict] = {}

    # 1. Category classifier
    category_data = frame[frame["category"].value_counts()[frame["category"]].values >= 10].copy()
    x_train, x_test, y_train, y_test = train_test_split(
        category_data["text"],
        category_data["category"],
        test_size=0.25,
        random_state=RANDOM_STATE,
        stratify=category_data["category"],
    )
    category_model = Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=8000, min_df=2)),
            (
                "model",
                LogisticRegression(
                    max_iter=1800,
                    class_weight="balanced",
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )
    category_model.fit(x_train, y_train)
    category_prediction = category_model.predict(x_test)
    evaluation["expense_category_classifier.joblib"] = classification_metrics(
        y_test, category_prediction
    )
    category_model.fit(category_data["text"], category_data["category"])
    joblib.dump(category_model, MODEL_DIR / "expense_category_classifier.joblib")
    metadata["expense_category_classifier.joblib"] = {
        "training_data": f"{len(category_data):,} synthetic labelled transactions",
        "generated_at": now,
        "features": ["description", "merchant"],
        "estimator": "TF-IDF + Logistic Regression",
        "purpose": "Demonstration transaction-category classification",
    }

    # Monthly feature table for regressors
    monthly = (
        frame.assign(month=frame["transaction_date"].dt.to_period("M").astype(str))
        .pivot_table(
            index="month",
            columns="transaction_type",
            values="amount",
            aggfunc="sum",
            fill_value=0,
        )
        .reset_index()
    )
    for column in ("INCOME", "EXPENSE"):
        if column not in monthly:
            monthly[column] = 0.0
    monthly = monthly.sort_values("month").reset_index(drop=True)
    monthly["month_index"] = np.arange(len(monthly), dtype=float)
    monthly["expense_lag_1"] = monthly["EXPENSE"].shift(1)
    monthly["expense_rolling_3"] = monthly["EXPENSE"].shift(1).rolling(3).mean()
    monthly["income_lag_1"] = monthly["INCOME"].shift(1)
    monthly["savings"] = monthly["INCOME"] - monthly["EXPENSE"]
    monthly["savings_lag_1"] = monthly["savings"].shift(1)
    monthly["savings_rolling_3"] = monthly["savings"].shift(1).rolling(3).mean()
    monthly = monthly.dropna().reset_index(drop=True)

    split = max(5, int(len(monthly) * 0.8))
    split = min(split, len(monthly) - 1)

    # 2. Monthly expense predictor
    expense_features = ["month_index", "income_lag_1", "expense_lag_1"]
    x_expense = monthly[expense_features]
    y_expense = monthly["EXPENSE"]
    expense_candidates = {
        "Linear Regression": Pipeline([("scale", StandardScaler()), ("model", LinearRegression())]),
        "Random Forest Regressor": RandomForestRegressor(
            n_estimators=300,
            min_samples_leaf=2,
            random_state=RANDOM_STATE,
        ),
    }
    expense_results: dict[str, dict[str, float]] = {}
    best_expense_name = ""
    best_expense_model = None
    best_expense_rmse = float("inf")
    for name, model in expense_candidates.items():
        model.fit(x_expense.iloc[:split], y_expense.iloc[:split])
        prediction = model.predict(x_expense.iloc[split:])
        result = {
            "mae": round(float(mean_absolute_error(y_expense.iloc[split:], prediction)), 2),
            "rmse": round(rmse(y_expense.iloc[split:], prediction), 2),
        }
        expense_results[name] = result
        if result["rmse"] < best_expense_rmse:
            best_expense_rmse = result["rmse"]
            best_expense_name = name
            best_expense_model = model
    assert best_expense_model is not None
    best_expense_model.fit(x_expense, y_expense)
    joblib.dump(best_expense_model, MODEL_DIR / "monthly_expense_predictor.joblib")
    evaluation["monthly_expense_predictor.joblib"] = {
        "best_model": best_expense_name,
        **expense_results[best_expense_name],
        "test_months": int(len(monthly) - split),
    }
    metadata["monthly_expense_predictor.joblib"] = {
        "training_data": f"{len(monthly):,} monthly observations derived from 10,000 transactions",
        "generated_at": now,
        "features": expense_features,
        "estimator": best_expense_name,
        "purpose": "Demonstration next-period expense estimation",
    }

    # 3. Savings predictor
    savings_features = ["income_lag_1", "expense_lag_1", "savings_lag_1"]
    x_savings = monthly[savings_features]
    y_savings = monthly["savings"]
    savings_model = RandomForestRegressor(
        n_estimators=300,
        min_samples_leaf=2,
        random_state=RANDOM_STATE,
    )
    savings_model.fit(x_savings.iloc[:split], y_savings.iloc[:split])
    savings_prediction = savings_model.predict(x_savings.iloc[split:])
    evaluation["savings_predictor.joblib"] = {
        "mae": round(float(mean_absolute_error(y_savings.iloc[split:], savings_prediction)), 2),
        "rmse": round(rmse(y_savings.iloc[split:], savings_prediction), 2),
        "test_months": int(len(monthly) - split),
    }
    savings_model.fit(x_savings, y_savings)
    joblib.dump(savings_model, MODEL_DIR / "savings_predictor.joblib")
    metadata["savings_predictor.joblib"] = {
        "training_data": f"{len(monthly):,} monthly observations derived from 10,000 transactions",
        "generated_at": now,
        "features": savings_features,
        "estimator": "Random Forest Regressor",
        "purpose": "Demonstration monthly savings estimation",
    }

    # 4. Rule-assisted risk classifier
    work = frame.copy()
    work["is_expense"] = (work["transaction_type"] == "EXPENSE").astype(int)
    work["hour"] = work["transaction_date"].dt.hour.fillna(12).astype(int)
    work["balance_after"] = pd.to_numeric(work["balance_after"], errors="coerce").fillna(0)
    anomaly_text = work["description"].str.contains(
        "high-value|emergency|international|unexpected|professional training",
        case=False,
        regex=True,
    )
    amount_threshold = work.loc[work["is_expense"] == 1, "amount"].quantile(0.985)
    work["risk_label"] = (
        (work["is_expense"] == 1)
        & (anomaly_text | (work["amount"] >= amount_threshold))
    ).astype(int)
    risk_features = ["amount", "is_expense", "hour", "balance_after"]
    x_train, x_test, y_train, y_test = train_test_split(
        work[risk_features],
        work["risk_label"],
        test_size=0.25,
        random_state=RANDOM_STATE,
        stratify=work["risk_label"],
    )
    risk_model = RandomForestClassifier(
        n_estimators=300,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=RANDOM_STATE,
    )
    risk_model.fit(x_train, y_train)
    risk_prediction = risk_model.predict(x_test)
    evaluation["financial_risk_classifier.joblib"] = classification_metrics(
        y_test, risk_prediction
    )
    risk_model.fit(work[risk_features], work["risk_label"])
    joblib.dump(risk_model, MODEL_DIR / "financial_risk_classifier.joblib")
    metadata["financial_risk_classifier.joblib"] = {
        "training_data": f"{len(work):,} synthetic rule-assisted risk observations",
        "generated_at": now,
        "features": risk_features,
        "estimator": "Random Forest Classifier",
        "purpose": "Educational transaction-risk indication",
        "label_note": "Rule-assisted synthetic labels; not a fraud determination",
    }

    # 5. Isolation Forest anomaly detector
    expense_rows = work[work["is_expense"] == 1].copy()
    known_outlier = anomaly_text.loc[expense_rows.index] | (
        expense_rows["amount"] >= amount_threshold
    )
    normal_features = expense_rows.loc[~known_outlier, ["amount"]]
    anomaly_model = IsolationForest(
        n_estimators=300,
        contamination=0.01,
        random_state=RANDOM_STATE,
    )
    anomaly_model.fit(normal_features)
    normal_prediction = anomaly_model.predict(normal_features)
    known_features = expense_rows.loc[known_outlier, ["amount"]]
    known_prediction = anomaly_model.predict(known_features) if len(known_features) else np.array([])
    evaluation["anomaly_detector.joblib"] = {
        "normal_acceptance_rate": round(float((normal_prediction == 1).mean()), 4),
        "known_outlier_detection_rate": round(
            float((known_prediction == -1).mean()) if len(known_prediction) else 0.0,
            4,
        ),
        "known_outlier_count": int(len(known_features)),
    }
    joblib.dump(anomaly_model, MODEL_DIR / "anomaly_detector.joblib")
    metadata["anomaly_detector.joblib"] = {
        "training_data": f"{len(normal_features):,} synthetic normal expense observations",
        "generated_at": now,
        "features": ["amount"],
        "estimator": "Isolation Forest",
        "purpose": "Educational statistical outlier detection",
    }

    (MODEL_DIR / "model_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    (MODEL_DIR / "model_evaluation_results.json").write_text(
        json.dumps(evaluation, indent=2), encoding="utf-8"
    )

    lines = [
        "# FinGuard AI Model Evaluation",
        "",
        "These results were generated from the included 10,000-row synthetic dataset.",
        "They demonstrate the engineering workflow and are not production-bank benchmarks.",
        "",
    ]
    for filename, metrics in evaluation.items():
        lines.extend([f"## {filename}", ""])
        for key, value in metrics.items():
            lines.append(f"- {key.replace('_', ' ').title()}: {value}")
        lines.append("")
    lines.extend(
        [
            "## Model governance notes",
            "",
            "- All training data in this package is synthetic.",
            "- Risk and anomaly outputs are decision-support indicators, not fraud findings.",
            "- A production deployment requires approved data, fairness testing, drift monitoring,",
            "  independent validation, access controls, and a documented human-review process.",
        ]
    )
    (MODEL_DIR / "MODEL_EVALUATION.md").write_text("\n".join(lines), encoding="utf-8")

    print("Trained and evaluated five bundled demonstration models.")
    for artifact, metrics in evaluation.items():
        print(f"- {artifact}: {metrics}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
