# 🧬 ToxiScan AI

**An explainable toxicity cockpit for faster molecule triage, cleaner storytelling, and high-impact visual screening.**

ToxiScan AI is a machine learning-powered web application built with Streamlit. It takes chemical structures (SMILES strings), processes their molecular descriptors, and predicts potential toxicity. More importantly, it provides **explainable AI (XAI)** by revealing the exact structural drivers that push the model's toxicity risk score up or down.

---

## ✨ Key Features

* **Single Molecule Scan:** Instantly predict the toxicity risk of a compound and visualize its structure.
* **Explainable Drivers:** View dynamic, bar-chart explanations showing exactly which chemical features (e.g., Aromatic Atom Count, LogP) influenced the model's decision.
* **Dual Compound Comparison:** A "Twin Lab" view to put two molecules side-by-side, perfect for presenting why one scaffold is safer than another.
* **Batch Screening:** Upload a CSV of SMILES strings to run high-throughput triage on multiple compounds at once.
* **Global Overview Deck:** View dataset metrics, model performance (Accuracy, ROC-AUC), and the top global feature importances learned during training.

---

## 🚀 Getting Started (Local Deployment)

Follow these steps to run ToxiScan AI on your local machine. 

### Prerequisites
* Python 3.9 or higher
* Git

### 1. Clone the Repository
Open your terminal or command prompt and run:
```bash
git clone [https://github.com/YOUR-USERNAME/ToxiScan-AI.git](https://github.com/YOUR-USERNAME/ToxiScan-AI.git)
cd ToxiScan-AI
```

### 2. Set Up a Virtual Environment
It is highly recommended to use a virtual environment to manage dependencies.
```bash
# Create the virtual environment
python -m venv venv

# Activate on Windows:
venv\Scripts\activate

# Activate on macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
With your environment active, install the required packages:
```bash
pip install -r requirements.txt
```

### 4. Train the Model (First-Time Setup)
Before the UI can make predictions, it needs a "brain." You must train the initial model artifact using the provided script and raw data.
```bash
python train_model.py --data-path data/tox21.csv
```
*This will generate a `toxiscan_artifact.pkl` file inside the `models/` directory containing the trained XGBoost/Random Forest model and global feature importances.*

### 5. Launch the Application
Once the model is trained, start the Streamlit interface:
```bash
streamlit run streamlit_app.py
```
*(If you are on Windows, you can also simply double-click the `run_toxiscan.bat` file in your file explorer!)*

The app will automatically open in your default web browser at `http://localhost:8501`.

---

## 📁 Project Structure

```text
ToxiScan-AI/
├── data/                      # Raw and processed datasets (e.g., Tox21)
├── models/                    # Serialized ML artifacts (.pkl files)
├── src/
│   └── toxiscan_ai/           # Core application package
│       ├── app_shell.py       # Main UI routing and page logic
│       ├── config.py          # Global path and configuration settings
│       ├── explainability.py  # SHAP and feature importance extraction
│       ├── inference.py       # Batch and single-prediction logic
│       ├── modeling.py        # ML model architecture definitions
│       ├── training.py        # Backend model training pipeline
│       ├── ui.py              # Custom CSS, HTML, and styling components
│       └── visualization.py   # RDKit image generation and plotting
├── predict_batch.py           # CLI tool for bulk predictions
├── prepare_dataset.py         # Data cleaning and merging script
├── preprocessing.py           # SMILES to molecular descriptor conversion
├── requirements.txt           # Python library dependencies
├── streamlit_app.py           # Entry point for the Streamlit UI
└── train_model.py             # CLI tool to trigger model training
```

---

## 🛠️ Built With

* **[Streamlit](https://streamlit.io/):** For the interactive, glass-morphism web interface.
* **[Scikit-Learn](https://scikit-learn.org/) / XGBoost:** For robust, tabular machine learning classification.
* **[SHAP](https://shap.readthedocs.io/):** For game-theoretic explainability of model predictions.
* **[RDKit](https://www.rdkit.org/) (Optional):** For chemoinformatics, SMILES parsing, and 2D molecule rendering.
* **[Pandas](https://pandas.pydata.org/):** For dataset manipulation and batch processing.

---

*Built for hackathons, built for impact.*
