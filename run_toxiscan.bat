@echo off
cd /d "%~dp0"

REM ── Check Python 3.11 is not blocked; use 3.14 if needed ──────────────────
py -3.11 -c "import pandas" >nul 2>&1
IF %ERRORLEVEL% EQU 0 (
    SET PYEXE=py -3.11
) ELSE (
    SET PYEXE=py -3.14
)

REM ── Make sure src/ is on the Python path ──────────────────────────────────
SET PYTHONPATH=%~dp0src

REM ── Step 1: Train if model doesn't exist yet ──────────────────────────────
IF NOT EXIST "models\toxiscan_artifact.pkl" (
    echo [ToxiScan] No trained model found. Running training first...
    %PYEXE% train_model.py --data-path data/raw/tox21.csv
)

REM ── Step 2: Launch the app ────────────────────────────────────────────────
echo [ToxiScan] Launching Streamlit app...
%PYEXE% -m streamlit run streamlit_app.py --server.port 8511
