"""
preprocessing.py — Molecular descriptor extraction from SMILES strings
Uses RDKit to compute 12 key molecular descriptors used as ML features.
"""

import pandas as pd
import numpy as np
from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors

# The 12 toxicity assay columns in Tox21
TOX_COLS = [
    "NR-AR", "NR-AR-LBD", "NR-AhR", "NR-Aromatase",
    "NR-ER", "NR-ER-LBD", "NR-PPAR-gamma",
    "SR-ARE", "SR-ATAD5", "SR-HSE", "SR-MMP", "SR-p53"
]

# The molecular features we compute
FEATURE_NAMES = [
    "MolWt", "LogP", "NumHDonors", "NumHAcceptors",
    "TPSA", "NumRotatableBonds", "NumAromaticRings",
    "NumHeavyAtoms", "FractionCSP3", "RingCount",
    "NumAliphaticRings", "MaxPartialCharge"
]


def smiles_to_features(smiles: str) -> dict | None:
    """
    Convert a SMILES string to a dictionary of molecular descriptors.
    Returns None if the SMILES is invalid.
    """
    if not smiles or not isinstance(smiles, str):
        return None

    smiles = smiles.strip()
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None

    try:
        # Partial charges for MaxPartialCharge
        from rdkit.Chem import AllChem
        AllChem.ComputeGasteigerCharges(mol)
        charges = [mol.GetAtomWithIdx(i).GetDoubleProp("_GasteigerCharge")
                   for i in range(mol.GetNumAtoms())]
        max_charge = max(abs(c) for c in charges if not np.isnan(c)) if charges else 0.0
    except Exception:
        max_charge = 0.0

    features = {
        "MolWt":              Descriptors.MolWt(mol),
        "LogP":               Descriptors.MolLogP(mol),
        "NumHDonors":         Descriptors.NumHDonors(mol),
        "NumHAcceptors":      Descriptors.NumHAcceptors(mol),
        "TPSA":               Descriptors.TPSA(mol),
        "NumRotatableBonds":  rdMolDescriptors.CalcNumRotatableBonds(mol),
        "NumAromaticRings":   rdMolDescriptors.CalcNumAromaticRings(mol),
        "NumHeavyAtoms":      mol.GetNumHeavyAtoms(),
        "FractionCSP3":       rdMolDescriptors.CalcFractionCSP3(mol),
        "RingCount":          rdMolDescriptors.CalcNumRings(mol),
        "NumAliphaticRings":  rdMolDescriptors.CalcNumAliphaticRings(mol),
        "MaxPartialCharge":   max_charge,
    }
    return features


def load_tox21(path: str, target_col: str = "NR-AhR"):
    """
    Load Tox21 CSV, compute descriptors, and return X, y for the given target assay.
    Rows where target is NaN are dropped. Invalid SMILES are skipped.
    """
    df = pd.read_csv(path)

    if target_col not in df.columns:
        raise ValueError(f"Column '{target_col}' not found. Available: {TOX_COLS}")

    # Drop rows with NaN in the chosen target column
    df = df.dropna(subset=[target_col]).reset_index(drop=True)

    rows = []
    valid_idx = []
    for i, smi in enumerate(df["smiles"]):
        feat = smiles_to_features(smi)
        if feat is not None:
            rows.append(feat)
            valid_idx.append(i)

    X = pd.DataFrame(rows, columns=FEATURE_NAMES)
    y = df[target_col].iloc[valid_idx].astype(int).reset_index(drop=True)

    print(f"[DATA] Loaded {len(X)} valid molecules for target '{target_col}'")
    print(f"[DATA] Class distribution — 0: {(y==0).sum()}, 1: {(y==1).sum()}")
    return X, y
