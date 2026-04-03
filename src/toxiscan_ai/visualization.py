from __future__ import annotations

from io import BytesIO

try:
    import matplotlib.pyplot as plt
except ImportError:  # pragma: no cover - depends on local environment
    plt = None

try:
    from rdkit import Chem
    from rdkit.Chem import Draw
except ImportError:  # pragma: no cover - depends on local environment
    Chem = None
    Draw = None


def molecule_to_image(smiles: str):
    if Chem is None or Draw is None:
        return None

    molecule = Chem.MolFromSmiles(smiles)
    if molecule is None:
        return None

    image = Draw.MolToImage(molecule, size=(420, 280))
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def plot_risk_meter(confidence: float):
    if plt is None:
        return None

    confidence = max(0.0, min(1.0, confidence))
    fig, ax = plt.subplots(figsize=(8, 1.6))
    ax.barh(["Risk"], [1.0], color="#dbe4f0")

    if confidence < 0.33:
        color = "#2f855a"
    elif confidence < 0.66:
        color = "#dd6b20"
    else:
        color = "#c53030"

    ax.barh(["Risk"], [confidence], color=color)
    ax.set_xlim(0, 1)
    ax.set_xlabel("Predicted toxicity probability")
    ax.set_title("Toxicity Risk Meter")
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(axis="x", alpha=0.2)
    fig.tight_layout()
    return fig


def plot_explanation(explanations: list[dict]):
    if plt is None:
        return None

    fig, ax = plt.subplots(figsize=(8, 4.5))

    if not explanations:
        ax.text(0.5, 0.5, "No explanation available", ha="center", va="center")
        ax.axis("off")
        fig.tight_layout()
        return fig

    features = [item["feature"] for item in explanations][::-1]
    values = [item["contribution"] for item in explanations][::-1]
    colors = ["#c53030" if value >= 0 else "#2f855a" for value in values]

    ax.barh(features, values, color=colors)
    ax.set_title("Top Driving Features")
    ax.set_xlabel("Contribution to prediction")
    ax.grid(axis="x", alpha=0.2)
    fig.tight_layout()
    return fig
