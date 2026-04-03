from __future__ import annotations

import argparse
import json
import pickle
from pathlib import Path

from sklearn.model_selection import train_test_split

from toxiscan_ai.config import ARTIFACT_PATH, DEFAULT_SMILES_COLUMN, DEFAULT_TARGET_COLUMN, PROCESSED_DATA_DIR
from toxiscan_ai.data import load_dataset
from toxiscan_ai.modeling import build_model, evaluate_model, get_global_feature_importance


def train_toxicity_model(
    data_path: str,
    artifact_path: str | Path = ARTIFACT_PATH,
    model_name: str = "xgboost",
    smiles_column: str = DEFAULT_SMILES_COLUMN,
    target_column: str = DEFAULT_TARGET_COLUMN,
    test_size: float = 0.2,
    random_state: int = 42,
    feature_backend: str | None = None,
) -> dict:
    dataset = load_dataset(
        data_path,
        smiles_column=smiles_column,
        target_column=target_column,
        feature_backend=feature_backend,
    )
    if dataset.y.nunique() < 2:
        raise ValueError(
            "Training requires at least two target classes. Check the selected target column or assay labels."
        )

    X_train, X_test, y_train, y_test = train_test_split(
        dataset.X,
        dataset.y,
        test_size=test_size,
        random_state=random_state,
        stratify=dataset.y,
    )

    model, actual_model_name = build_model(model_name)
    model.fit(X_train, y_train)

    metrics = evaluate_model(model, X_test, y_test)
    feature_names = dataset.X.columns.tolist()
    global_importance = get_global_feature_importance(model, feature_names)

    artifact = {
        "model": model,
        "feature_names": feature_names,
        "metrics": metrics,
        "global_feature_importance": global_importance,
        "metadata": {
            "model_name": actual_model_name,
            "num_samples": int(len(dataset.X)),
            "num_features": int(dataset.X.shape[1]),
            "dropped_rows": int(dataset.dropped_rows),
            "positive_rate": float(dataset.y.mean()),
            "target_column": target_column,
            "smiles_column": dataset.source_smiles_column,
            "label_source": dataset.label_source,
            "feature_backend": dataset.feature_backend,
        },
    }

    artifact_path = Path(artifact_path)
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    with artifact_path.open("wb") as file:
        pickle.dump(artifact, file)

    processed_path = PROCESSED_DATA_DIR / "descriptor_dataset.csv"
    processed_path.parent.mkdir(parents=True, exist_ok=True)
    processed_frame = dataset.X.copy()
    processed_frame[dataset.source_smiles_column] = dataset.smiles
    processed_frame[target_column] = dataset.y
    processed_frame.to_csv(processed_path, index=False)

    return artifact


def main() -> int:
    parser = argparse.ArgumentParser(description="Train the ToxiScan AI drug toxicity predictor.")
    parser.add_argument("--data-path", required=True, help="Path to the CSV dataset.")
    parser.add_argument(
        "--artifact-path",
        default=str(ARTIFACT_PATH),
        help="Where to save the trained model artifact.",
    )
    parser.add_argument("--model", default="xgboost", help="Model choice: xgboost or random_forest.")
    parser.add_argument(
        "--smiles-column",
        default=DEFAULT_SMILES_COLUMN,
        help="Column containing SMILES strings.",
    )
    parser.add_argument(
        "--target-column",
        default=DEFAULT_TARGET_COLUMN,
        help="Binary target column. If missing, Tox21 assay columns are combined automatically.",
    )
    parser.add_argument("--test-size", type=float, default=0.2, help="Fraction reserved for testing.")
    parser.add_argument(
        "--feature-backend",
        default=None,
        help="Optional feature backend override: rdkit or smiles_structural.",
    )
    args = parser.parse_args()

    artifact = train_toxicity_model(
        data_path=args.data_path,
        artifact_path=args.artifact_path,
        model_name=args.model,
        smiles_column=args.smiles_column,
        target_column=args.target_column,
        test_size=args.test_size,
        feature_backend=args.feature_backend,
    )

    print("Training complete.")
    print(json.dumps(artifact["metadata"], indent=2))
    print(json.dumps(artifact["metrics"], indent=2))
    print("Top global features:")
    for item in artifact["global_feature_importance"][:8]:
        print(f"- {item['feature']}: {item['importance']:.4f}")

    return 0
