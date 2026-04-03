from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

import pandas as pd

from toxiscan_ai.config import (
    DEFAULT_SMILES_COLUMN,
    DEFAULT_TARGET_COLUMN,
    SMILES_COLUMN_CANDIDATES,
    TOX21_TARGET_COLUMNS,
)
from toxiscan_ai.features import build_feature_frame, get_default_feature_backend


@dataclass
class DatasetBundle:
    X: pd.DataFrame
    y: pd.Series
    smiles: pd.Series
    dropped_rows: int
    source_smiles_column: str
    label_source: str
    feature_backend: str
    summary: dict[str, Any]


def infer_smiles_column(df: pd.DataFrame, preferred: str = DEFAULT_SMILES_COLUMN) -> str:
    if preferred in df.columns:
        return preferred

    for column in SMILES_COLUMN_CANDIDATES:
        if column in df.columns:
            return column

    raise ValueError(
        "Could not find a SMILES column. Tried: "
        + ", ".join(dict.fromkeys([preferred, *SMILES_COLUMN_CANDIDATES]))
    )


def _to_numeric_target(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def binarize_target(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        numeric = series.astype(float)
        binary = numeric.gt(0).astype("Int64")
        binary[numeric.isna()] = pd.NA
        return binary

    numeric = _to_numeric_target(series)
    if numeric.notna().any():
        binary = numeric.gt(0).astype("Int64")
        binary[numeric.isna()] = pd.NA
        return binary

    normalized = series.astype("string").str.strip().str.lower()
    mapping = {
        "1": 1,
        "true": 1,
        "yes": 1,
        "positive": 1,
        "toxic": 1,
        "0": 0,
        "false": 0,
        "no": 0,
        "negative": 0,
        "non-toxic": 0,
        "nontoxic": 0,
    }
    return normalized.map(mapping).astype("Int64")


def resolve_target(df: pd.DataFrame, target_column: str = DEFAULT_TARGET_COLUMN) -> tuple[pd.Series, str]:
    if target_column in df.columns:
        return binarize_target(df[target_column]), target_column

    available_tox21_targets = [column for column in TOX21_TARGET_COLUMNS if column in df.columns]
    if not available_tox21_targets:
        raise ValueError(
            f"Could not find '{target_column}' or supported Tox21 assay columns in the dataset."
        )

    assay_frame = df[available_tox21_targets].apply(pd.to_numeric, errors="coerce")
    has_any_label = assay_frame.notna().any(axis=1)
    is_positive = assay_frame.fillna(0).gt(0).any(axis=1)
    derived = pd.Series(pd.NA, index=df.index, dtype="Int64")
    derived.loc[has_any_label] = is_positive.loc[has_any_label].astype(int)
    return derived, "derived_any_tox21_assay"


def summarize_raw_dataset(
    csv_path: str | Path,
    smiles_column: str = DEFAULT_SMILES_COLUMN,
    target_column: str = DEFAULT_TARGET_COLUMN,
    feature_backend: str | None = None,
) -> dict[str, Any]:
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found: {csv_path}")

    feature_backend = feature_backend or get_default_feature_backend()

    df = pd.read_csv(csv_path)
    actual_smiles_column = infer_smiles_column(df, smiles_column)
    target, label_source = resolve_target(df, target_column)

    descriptor_frame, valid_indices = build_feature_frame(
        df[actual_smiles_column].tolist(),
        backend=feature_backend,
    )
    valid_smiles_mask = pd.Series(False, index=df.index)
    valid_smiles_mask.iloc[valid_indices] = True
    valid_target_mask = target.notna()
    final_mask = valid_smiles_mask & valid_target_mask

    summary = {
        "dataset_path": str(csv_path),
        "num_rows_raw": int(len(df)),
        "source_smiles_column": actual_smiles_column,
        "label_source": label_source,
        "feature_backend": feature_backend,
        "available_tox21_assays": [column for column in TOX21_TARGET_COLUMNS if column in df.columns],
        "num_rows_with_valid_smiles": int(valid_smiles_mask.sum()),
        "num_rows_with_valid_target": int(valid_target_mask.sum()),
        "num_rows_ready_for_training": int(final_mask.sum()),
        "num_invalid_smiles": int((~valid_smiles_mask).sum()),
        "num_missing_targets": int((~valid_target_mask).sum()),
    }

    if not descriptor_frame.empty:
        summary["num_descriptor_features"] = int(descriptor_frame.shape[1])

    if final_mask.any():
        cleaned_target = target.loc[final_mask].astype(int)
        summary["class_balance"] = {
            "non_toxic": int((cleaned_target == 0).sum()),
            "toxic": int((cleaned_target == 1).sum()),
            "positive_rate": float(cleaned_target.mean()),
        }
    else:
        summary["class_balance"] = {
            "non_toxic": 0,
            "toxic": 0,
            "positive_rate": 0.0,
        }

    return summary


def save_dataset_summary(summary: dict[str, Any], output_path: str | Path) -> None:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")


def load_dataset(
    csv_path: str | Path,
    smiles_column: str = DEFAULT_SMILES_COLUMN,
    target_column: str = DEFAULT_TARGET_COLUMN,
    feature_backend: str | None = None,
) -> DatasetBundle:
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found: {csv_path}")

    feature_backend = feature_backend or get_default_feature_backend()

    df = pd.read_csv(csv_path)
    actual_smiles_column = infer_smiles_column(df, smiles_column)

    target, label_source = resolve_target(df, target_column)
    descriptors, valid_indices = build_feature_frame(
        df[actual_smiles_column].tolist(),
        backend=feature_backend,
    )

    if descriptors.empty:
        raise ValueError("No valid molecules were found after feature extraction.")

    filtered_df = df.iloc[valid_indices].copy().reset_index(drop=True)
    filtered_target = target.iloc[valid_indices].reset_index(drop=True)
    valid_target_mask = filtered_target.notna()

    descriptors = descriptors.reset_index(drop=True)
    descriptors = descriptors.loc[valid_target_mask].reset_index(drop=True)
    filtered_smiles = filtered_df.loc[valid_target_mask, actual_smiles_column].reset_index(drop=True)
    filtered_target = filtered_target.loc[valid_target_mask].astype(int).reset_index(drop=True)
    dropped_rows = len(df) - len(filtered_target)

    summary = summarize_raw_dataset(
        csv_path,
        smiles_column=smiles_column,
        target_column=target_column,
        feature_backend=feature_backend,
    )
    if descriptors.empty:
        raise ValueError(
            "No rows remained after filtering invalid SMILES and missing targets. Check the dataset columns."
        )

    return DatasetBundle(
        X=descriptors,
        y=filtered_target,
        smiles=filtered_smiles,
        dropped_rows=dropped_rows,
        source_smiles_column=actual_smiles_column,
        label_source=label_source,
        feature_backend=feature_backend,
        summary=summary,
    )
