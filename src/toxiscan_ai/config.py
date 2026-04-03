from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
MODEL_DIR = ROOT_DIR / "models"
ARTIFACT_PATH = MODEL_DIR / "toxiscan_artifact.pkl"

DEFAULT_SMILES_COLUMN = "smiles"
DEFAULT_TARGET_COLUMN = "toxicity"
SMILES_COLUMN_CANDIDATES = [
    "smiles",
    "SMILES",
    "canonical_smiles",
    "Canonical_SMILES",
    "mol_smiles",
    "molecule_smiles",
]

TOX21_TARGET_COLUMNS = [
    "NR-AR",
    "NR-AR-LBD",
    "NR-AhR",
    "NR-Aromatase",
    "NR-ER",
    "NR-ER-LBD",
    "NR-PPAR-gamma",
    "SR-ARE",
    "SR-ATAD5",
    "SR-HSE",
    "SR-MMP",
    "SR-p53",
]
