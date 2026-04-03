from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score


def build_model(model_name: str = "xgboost") -> tuple[Any, str]:
    normalized = model_name.strip().lower()

    # XGBoost or gradient_boosting — try XGBoost first, fall back to sklearn GBC
    if normalized in ("xgboost", "gradient_boosting"):
        try:
            from xgboost import XGBClassifier
            model = XGBClassifier(
                n_estimators=400,
                max_depth=5,
                learning_rate=0.05,
                subsample=0.9,
                colsample_bytree=0.9,
                objective="binary:logistic",
                eval_metric="logloss",
                random_state=42,
                n_jobs=1,
            )
            return model, "XGBoost"
        except Exception:
            pass

        # Pure scikit-learn — no DLLs, works everywhere
        model = GradientBoostingClassifier(
            n_estimators=400,
            max_depth=5,
            learning_rate=0.05,
            subsample=0.9,
            random_state=42,
        )
        return model, "Gradient Boosting"

    if normalized == "random_forest":
        model = RandomForestClassifier(
            n_estimators=400,
            max_depth=None,
            min_samples_split=4,
            class_weight="balanced",
            random_state=42,
            n_jobs=1,
        )
        return model, "Random Forest"

    raise ValueError(f"Unsupported model '{model_name}'. Use 'xgboost' or 'random_forest'.")


def evaluate_model(model: Any, X_test, y_test) -> dict[str, float]:
    predictions = model.predict(X_test)

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(X_test)[:, 1]
    else:
        probabilities = np.asarray(predictions, dtype=float)

    try:
        roc_auc = float(roc_auc_score(y_test, probabilities))
    except ValueError:
        roc_auc = float("nan")

    return {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "precision": float(precision_score(y_test, predictions, zero_division=0)),
        "recall": float(recall_score(y_test, predictions, zero_division=0)),
        "f1": float(f1_score(y_test, predictions, zero_division=0)),
        "roc_auc": roc_auc,
    }


def get_global_feature_importance(model: Any, feature_names: list[str]) -> list[dict[str, float]]:
    if not hasattr(model, "feature_importances_"):
        return []

    pairs = [
        {"feature": feature, "importance": float(score)}
        for feature, score in zip(feature_names, model.feature_importances_)
    ]
    pairs.sort(key=lambda item: item["importance"], reverse=True)
    return pairs
