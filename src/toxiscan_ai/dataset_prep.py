from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from toxiscan_ai.config import DEFAULT_SMILES_COLUMN, DEFAULT_TARGET_COLUMN, PROCESSED_DATA_DIR
from toxiscan_ai.data import load_dataset, save_dataset_summary, summarize_raw_dataset


def prepare_dataset(
    data_path: str | Path,
    output_path: str | Path = PROCESSED_DATA_DIR / "training_ready_tox21.csv",
    summary_path: str | Path = PROCESSED_DATA_DIR / "dataset_summary.json",
    smiles_column: str = DEFAULT_SMILES_COLUMN,
    target_column: str = DEFAULT_TARGET_COLUMN,
    feature_backend: str | None = None,
) -> dict:
    dataset = load_dataset(
        data_path,
        smiles_column=smiles_column,
        target_column=target_column,
        feature_backend=feature_backend,
    )

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    prepared_frame = dataset.X.copy()
    prepared_frame[dataset.source_smiles_column] = dataset.smiles
    prepared_frame[target_column] = dataset.y
    prepared_frame.to_csv(output_path, index=False)

    summary = summarize_raw_dataset(
        data_path,
        smiles_column=smiles_column,
        target_column=target_column,
        feature_backend=feature_backend,
    )
    summary["prepared_dataset_path"] = str(output_path)
    summary["label_source"] = dataset.label_source
    summary["source_smiles_column"] = dataset.source_smiles_column
    save_dataset_summary(summary, summary_path)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare a clean training-ready toxicity dataset.")
    parser.add_argument("--data-path", required=True, help="Path to the raw CSV dataset.")
    parser.add_argument(
        "--output-path",
        default=str(PROCESSED_DATA_DIR / "training_ready_tox21.csv"),
        help="Path for the cleaned descriptor dataset.",
    )
    parser.add_argument(
        "--summary-path",
        default=str(PROCESSED_DATA_DIR / "dataset_summary.json"),
        help="Path for the preparation summary JSON.",
    )
    parser.add_argument(
        "--smiles-column",
        default=DEFAULT_SMILES_COLUMN,
        help="Preferred SMILES column name. Common alternatives are auto-detected.",
    )
    parser.add_argument(
        "--target-column",
        default=DEFAULT_TARGET_COLUMN,
        help="Preferred target column. If absent, Tox21 assays are merged into one binary label.",
    )
    parser.add_argument(
        "--feature-backend",
        default=None,
        help="Optional feature backend override: rdkit or smiles_structural.",
    )
    args = parser.parse_args()

    summary = prepare_dataset(
        data_path=args.data_path,
        output_path=args.output_path,
        summary_path=args.summary_path,
        smiles_column=args.smiles_column,
        target_column=args.target_column,
        feature_backend=args.feature_backend,
    )
    print("Dataset preparation complete.")
    print(json.dumps(summary, indent=2))
    return 0
