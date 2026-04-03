from __future__ import annotations

from typing import Any

import numpy as np


def _flatten_shap_values(values: Any) -> np.ndarray:
    array = np.asarray(values)

    if array.ndim == 1:
        return array
    if array.ndim == 2:
        return array[0]
    if array.ndim == 3:
        class_index = 1 if array.shape[-1] > 1 else 0
        return array[0, :, class_index]

    raise ValueError("Unsupported SHAP value shape.")


def explain_prediction(model: Any, sample_frame, top_k: int = 8) -> tuple[list[dict[str, float]], str]:
    try:
        import shap

        explainer = shap.Explainer(model)
        shap_values = explainer(sample_frame)
        values = _flatten_shap_values(shap_values.values)

        contributions = []
        for feature, value, original in zip(sample_frame.columns, values, sample_frame.iloc[0].tolist()):
            contributions.append(
                {
                    "feature": feature,
                    "contribution": float(value),
                    "value": float(original),
                }
            )

        contributions.sort(key=lambda item: abs(item["contribution"]), reverse=True)
        return contributions[:top_k], "SHAP"
    except Exception:
        if hasattr(model, "feature_importances_"):
            importances = np.asarray(model.feature_importances_)
            contributions = []
            for feature, importance, original in zip(
                sample_frame.columns,
                importances,
                sample_frame.iloc[0].tolist(),
            ):
                contributions.append(
                    {
                        "feature": feature,
                        "contribution": float(importance),
                        "value": float(original),
                    }
                )

            contributions.sort(key=lambda item: item["contribution"], reverse=True)
            return contributions[:top_k], "Model feature importance fallback"

        return [], "No explanation available"

