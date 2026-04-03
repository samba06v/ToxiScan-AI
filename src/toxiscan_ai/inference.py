from __future__ import annotations

import argparse
import pickle
from pathlib import Path

import pandas as pd

from toxiscan_ai.config import ARTIFACT_PATH, DEFAULT_SMILES_COLUMN
from toxiscan_ai.explainability import explain_prediction
from toxiscan_ai.features import smiles_to_features


def load_artifact(artifact_path: str | Path = ARTIFACT_PATH) -> dict:
    artifact_path = Path(artifact_path)
    if not artifact_path.exists():
        raise FileNotFoundError(
            f"Model artifact not found at {artifact_path}. Train the model first with train_model.py."
        )

    with artifact_path.open("rb") as file:
        return pickle.load(file)


def _prepare_feature_frame(
    smiles: str,
    feature_names: list[str],
    feature_backend: str | None = None,
) -> pd.DataFrame:
    features = smiles_to_features(smiles, backend=feature_backend)
    if features is None:
        raise ValueError("Invalid SMILES string. Please enter a valid molecule.")

    frame = pd.DataFrame([features])
    return frame.reindex(columns=feature_names)


def predict_single_smiles(smiles: str, artifact_path: str | Path = ARTIFACT_PATH) -> dict:
    artifact = load_artifact(artifact_path)
    model = artifact["model"]
    feature_names = artifact["feature_names"]
    feature_backend = artifact.get("metadata", {}).get("feature_backend")

    feature_frame = _prepare_feature_frame(smiles, feature_names, feature_backend=feature_backend)

    if hasattr(model, "predict_proba"):
        toxicity_probability = float(model.predict_proba(feature_frame)[0][1])
        prediction = int(toxicity_probability >= 0.5)
        confidence = max(toxicity_probability, 1.0 - toxicity_probability)
    else:
        prediction = int(model.predict(feature_frame)[0])
        toxicity_probability = float(prediction)
        confidence = float(prediction)

    explanations, explanation_mode = explain_prediction(model, feature_frame)

    return {
        "smiles": smiles,
        "prediction": prediction,
        "toxicity_probability": toxicity_probability,
        "confidence": confidence,
        "features": feature_frame.iloc[0].to_dict(),
        "explanations": explanations,
        "explanation_mode": explanation_mode,
    }


def predict_batch_from_frame(
    frame: pd.DataFrame,
    artifact_path: str | Path = ARTIFACT_PATH,
    smiles_column: str = DEFAULT_SMILES_COLUMN,
) -> pd.DataFrame:
    if smiles_column not in frame.columns:
        raise ValueError(f"Expected a '{smiles_column}' column in the uploaded CSV.")

    predictions = []
    for smiles in frame[smiles_column].fillna("").tolist():
        try:
            result = predict_single_smiles(smiles, artifact_path)
            predictions.append(
                {
                    smiles_column: smiles,
                    "prediction": "Toxic" if result["prediction"] == 1 else "Non-Toxic",
                    "toxicity_probability": round(result["toxicity_probability"], 4),
                    "confidence": round(result["confidence"], 4),
                    "top_driver": result["explanations"][0]["feature"] if result["explanations"] else None,
                }
            )
        except Exception as exc:
            predictions.append(
                {
                    smiles_column: smiles,
                    "prediction": "Error",
                    "toxicity_probability": None,
                    "confidence": None,
                    "top_driver": str(exc),
                }
            )

    return pd.DataFrame(predictions)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run batch toxicity prediction from a CSV file.")
    parser.add_argument("--input", required=True, help="Path to CSV input file containing a smiles column.")
    parser.add_argument(
        "--output",
        default="data/processed/batch_predictions.csv",
        help="Path to save predictions CSV.",
    )
    parser.add_argument(
        "--artifact-path",
        default=str(ARTIFACT_PATH),
        help="Path to the trained model artifact.",
    )
    parser.add_argument(
        "--smiles-column",
        default=DEFAULT_SMILES_COLUMN,
        help="Column name containing SMILES strings.",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    frame = pd.read_csv(input_path)
    predictions = predict_batch_from_frame(frame, args.artifact_path, args.smiles_column)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(output_path, index=False)
    print(f"Saved predictions to {output_path}")
    return 0
