from __future__ import annotations

from collections import Counter
import re
from typing import Iterable

import pandas as pd

try:
    from rdkit import Chem
    from rdkit.Chem import Descriptors, Lipinski, rdMolDescriptors
except ImportError:  # pragma: no cover - depends on local environment
    Chem = None
    Descriptors = None
    Lipinski = None
    rdMolDescriptors = None


FEATURE_BACKEND_RDKIT = "rdkit"
FEATURE_BACKEND_SMILES = "smiles_structural"

ATOM_TOKEN_PATTERN = re.compile(
    r"Cl|Br|Si|Na|Li|Mg|Ca|Zn|Fe|Cu|Mn|Hg|Al|Se|As|B|C|N|O|S|P|F|I|c|n|o|s|p"
)
RING_PATTERN = re.compile(r"%\d{2}|\d")
BRACKET_PATTERN = re.compile(r"\[[^\]]+\]")


def rdkit_available() -> bool:
    return Chem is not None and Descriptors is not None and Lipinski is not None and rdMolDescriptors is not None


def get_default_feature_backend() -> str:
    return FEATURE_BACKEND_RDKIT if rdkit_available() else FEATURE_BACKEND_SMILES


def require_rdkit() -> None:
    if not rdkit_available():
        raise ImportError(
            "RDKit is required for RDKit descriptor generation. Install dependencies with "
            "`pip install -r requirements.txt` or install RDKit via conda first."
        )


def _is_plausible_smiles(smiles: str) -> bool:
    if not isinstance(smiles, str):
        return False

    candidate = smiles.strip()
    if not candidate:
        return False
    if candidate.count("(") != candidate.count(")"):
        return False
    if not ATOM_TOKEN_PATTERN.search(candidate):
        return False
    return True


def smiles_to_molecule(smiles: str):
    require_rdkit()

    if not isinstance(smiles, str) or not smiles.strip():
        return None

    return Chem.MolFromSmiles(smiles.strip())


def smiles_to_rdkit_features(smiles: str) -> dict[str, float] | None:
    mol = smiles_to_molecule(smiles)
    if mol is None:
        return None

    return {
        "MolWt": Descriptors.MolWt(mol),
        "ExactMolWt": Descriptors.ExactMolWt(mol),
        "LogP": Descriptors.MolLogP(mol),
        "TPSA": rdMolDescriptors.CalcTPSA(mol),
        "MolMR": Descriptors.MolMR(mol),
        "HeavyAtomCount": Descriptors.HeavyAtomCount(mol),
        "NumValenceElectrons": Descriptors.NumValenceElectrons(mol),
        "NumHDonors": Lipinski.NumHDonors(mol),
        "NumHAcceptors": Lipinski.NumHAcceptors(mol),
        "NumRotatableBonds": Lipinski.NumRotatableBonds(mol),
        "RingCount": Lipinski.RingCount(mol),
        "FractionCSP3": Lipinski.FractionCSP3(mol),
        "NumAromaticRings": Lipinski.NumAromaticRings(mol),
        "NumAliphaticRings": Lipinski.NumAliphaticRings(mol),
        "NumSaturatedRings": Lipinski.NumSaturatedRings(mol),
        "LabuteASA": rdMolDescriptors.CalcLabuteASA(mol),
    }


def smiles_to_structural_features(smiles: str) -> dict[str, float] | None:
    if not _is_plausible_smiles(smiles):
        return None

    text = smiles.strip()
    atom_tokens = ATOM_TOKEN_PATTERN.findall(text)
    if not atom_tokens:
        return None

    counts = Counter(atom_tokens)
    atom_count = len(atom_tokens)
    aromatic_count = sum(1 for token in atom_tokens if token.islower())
    halogen_count = sum(counts[token] for token in ["F", "Cl", "Br", "I"])
    hetero_count = atom_count - counts.get("C", 0) - counts.get("c", 0)
    bracket_count = len(BRACKET_PATTERN.findall(text))
    ring_tokens = len(RING_PATTERN.findall(text))

    double_bond_count = text.count("=")
    triple_bond_count = text.count("#")
    branch_count = text.count("(")
    stereo_count = text.count("@")
    charge_positive = text.count("+")
    charge_negative = text.count("-")
    directional_bond_count = text.count("/") + text.count("\\")
    fragment_count = text.count(".") + 1
    carbonyl_count = text.count("C(=O)") + text.count("c(=O)")
    amide_like_count = text.count("NC(=O)") + text.count("C(=O)N")
    hydroxyl_like_count = text.count("[OH]") + text.count("OH")

    return {
        "SmilesLength": float(len(text)),
        "AtomTokenCount": float(atom_count),
        "UniqueAtomTypes": float(len(set(atom_tokens))),
        "CarbonCount": float(counts.get("C", 0) + counts.get("c", 0)),
        "NitrogenCount": float(counts.get("N", 0) + counts.get("n", 0)),
        "OxygenCount": float(counts.get("O", 0) + counts.get("o", 0)),
        "SulfurCount": float(counts.get("S", 0) + counts.get("s", 0)),
        "PhosphorusCount": float(counts.get("P", 0) + counts.get("p", 0)),
        "FluorineCount": float(counts.get("F", 0)),
        "ChlorineCount": float(counts.get("Cl", 0)),
        "BromineCount": float(counts.get("Br", 0)),
        "IodineCount": float(counts.get("I", 0)),
        "AromaticAtomCount": float(aromatic_count),
        "HalogenCount": float(halogen_count),
        "HeteroAtomCount": float(hetero_count),
        "BracketAtomCount": float(bracket_count),
        "ApproxRingClosures": float(ring_tokens / 2.0),
        "BranchCount": float(branch_count),
        "DoubleBondCount": float(double_bond_count),
        "TripleBondCount": float(triple_bond_count),
        "StereoMarkerCount": float(stereo_count),
        "ChargePositiveCount": float(charge_positive),
        "ChargeNegativeCount": float(charge_negative),
        "DirectionalBondCount": float(directional_bond_count),
        "FragmentCount": float(fragment_count),
        "CarbonylPatternCount": float(carbonyl_count),
        "AmideLikePatternCount": float(amide_like_count),
        "HydroxylLikePatternCount": float(hydroxyl_like_count),
        "AromaticFraction": float(aromatic_count / atom_count),
        "HeteroFraction": float(hetero_count / atom_count),
        "HalogenFraction": float(halogen_count / atom_count),
        "ContainsAromatic": float(aromatic_count > 0),
        "ContainsCharge": float((charge_positive + charge_negative) > 0),
        "ContainsHalogen": float(halogen_count > 0),
        "ContainsSulfur": float((counts.get("S", 0) + counts.get("s", 0)) > 0),
        "ContainsPhosphorus": float((counts.get("P", 0) + counts.get("p", 0)) > 0),
    }


def smiles_to_features(smiles: str, backend: str | None = None) -> dict[str, float] | None:
    backend = backend or get_default_feature_backend()

    if backend == FEATURE_BACKEND_RDKIT:
        return smiles_to_rdkit_features(smiles)
    if backend == FEATURE_BACKEND_SMILES:
        return smiles_to_structural_features(smiles)

    raise ValueError(f"Unsupported feature backend '{backend}'.")


def build_feature_frame(
    smiles_values: Iterable[str],
    backend: str | None = None,
) -> tuple[pd.DataFrame, list[int]]:
    backend = backend or get_default_feature_backend()
    records: list[dict[str, float]] = []
    valid_indices: list[int] = []

    for idx, smiles in enumerate(smiles_values):
        features = smiles_to_features(smiles, backend=backend)
        if features is None:
            continue

        records.append(features)
        valid_indices.append(idx)

    feature_frame = pd.DataFrame(records)
    return feature_frame, valid_indices
