from __future__ import annotations

import pandas as pd
import streamlit as st

from toxiscan_ai.config import ARTIFACT_PATH
from toxiscan_ai.inference import load_artifact, predict_batch_from_frame, predict_single_smiles
from toxiscan_ai.ui import (
    SCENE_ORDER,
    mount_scene,
    render_empty_panel,
    render_explanation_bars,
    render_sample_list,
    render_scene_header,
    render_scene_intro,
)
from toxiscan_ai.visualization import molecule_to_image, plot_risk_meter


SAMPLE_MOLECULES = {
    "Aspirin": "CC(=O)OC1=CC=CC=C1C(=O)O",
    "Caffeine": "Cn1cnc2n(C)c(=O)n(C)c(=O)c12",
    "Ibuprofen": "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",
    "Acetaminophen": "CC(=O)NC1=CC=C(O)C=C1",
    "Nicotine": "CN1CCC[C@H]1C2=CN=CC=C2",
}


@st.cache_resource
def get_artifact():
    return load_artifact(ARTIFACT_PATH)


def initialize_state() -> None:
    defaults = {
        "single_smiles_input": SAMPLE_MOLECULES["Aspirin"],
        "single_result": None,
        "single_error": None,
        "compare_smiles_a": SAMPLE_MOLECULES["Aspirin"],
        "compare_smiles_b": SAMPLE_MOLECULES["Caffeine"],
        "compare_result_a": None,
        "compare_result_b": None,
        "compare_error": None,
        "batch_predictions": None,
        "batch_error": None,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def load_sample_into_state(target_key: str, sample_name: str) -> None:
    st.session_state[target_key] = SAMPLE_MOLECULES[sample_name]


def render_result_panel(result: dict, heading: str, stacked_mode: bool = False) -> None:
    status = "Potentially Toxic" if result["prediction"] == 1 else "Lower Toxicity Signal"
    probability = result["toxicity_probability"]
    confidence = result["confidence"]

    st.markdown(
        f"""
        <section class="glass-note">
          <span class="note-kicker">{heading}</span>
          <h2>{status}</h2>
          <p>
            This molecule has an estimated toxicity risk of {probability * 100:.1f}% with
            model confidence of {confidence * 100:.1f}%. Use this panel to narrate the
            structural drivers behind the call rather than showing only a binary label.
          </p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    # If stacked_mode is True, we draw the image and stats sequentially (top to bottom)
    # If stacked_mode is False, we split them left/right using st.columns
    
    if not stacked_mode:
        visual_col, stats_col = st.columns([0.9, 1.1], gap="large")
    else:
        visual_col = stats_col = st.container()

    with visual_col:
        molecule_image = molecule_to_image(result["smiles"])
        if molecule_image is not None:
            st.image(molecule_image, caption="Molecule preview", use_container_width=True)
        else:
            st.markdown(
                render_empty_panel(
                    "Structure preview unavailable",
                    "RDKit is not available in this runtime, so the app is using structural SMILES features instead.",
                ),
                unsafe_allow_html=True,
            )

    with stats_col:
        # To avoid the nesting crash in stacked mode, we simply display the metrics sequentially
        if not stacked_mode:
            metric_a, metric_b, metric_c = st.columns(3)
            metric_a.metric("Prediction", "Toxic" if result["prediction"] == 1 else "Non-Toxic")
            metric_b.metric("Risk", f"{probability * 100:.1f}%")
            metric_c.metric("Confidence", f"{confidence * 100:.1f}%")
        else:
            # Display metrics sequentially to avoid violating Streamlit's nesting rules
            st.metric("Prediction", "Toxic" if result["prediction"] == 1 else "Non-Toxic")
            st.metric("Risk", f"{probability * 100:.1f}%")
            st.metric("Confidence", f"{confidence * 100:.1f}%")

        risk_chart = plot_risk_meter(probability)
        if risk_chart is not None:
            st.pyplot(risk_chart)
        else:
            st.progress(float(probability), text=f"Toxicity risk meter: {probability * 100:.1f}%")

        st.markdown(render_explanation_bars(result["explanations"]), unsafe_allow_html=True)

        if result.get("explanation_mode"):
            st.caption(f"Explanation mode: {result['explanation_mode']}")


def render_overview(metadata: dict, metrics: dict, artifact: dict) -> None:
    st.markdown(render_scene_intro("Overview"), unsafe_allow_html=True)

    left, right = st.columns([1.15, 0.85], gap="large")
    with left:
        st.markdown(
            """
            <section class="glass-note">
              <span class="note-kicker">Pipeline</span>
              <h2>SMILES -> Features -> Model -> Risk -> Explanation</h2>
              <p>
                The app turns molecules into engineered descriptors or structural SMILES signals,
                predicts toxicity risk, and then explains which learned properties pushed that
                prediction upward or downward.
              </p>
            </section>
            """,
            unsafe_allow_html=True,
        )
        st.code(
            "SMILES string -> feature generation -> classifier -> toxicity score -> driver analysis",
            language="text",
        )
        st.markdown(render_sample_list(), unsafe_allow_html=True)

    with right:
        metric_a, metric_b, metric_c = st.columns(3)
        metric_a.metric("Model", str(metadata.get("model_name", "unknown")).replace("_", " ").title())
        metric_b.metric("Feature backend", str(metadata.get("feature_backend", "unknown")).replace("_", " ").title())
        metric_c.metric("Compounds", f"{int(metadata.get('num_samples', 0)):,}")

        st.markdown(
            """
            <section class="glass-note">
              <span class="note-kicker">Judge angle</span>
              <h2>What makes this feel more real than a notebook</h2>
              <p>
                The project frames toxicity prediction as a usable screening assistant, not just a
                classification script. That means better documentation, a live interface, and a
                clearer story about why the model made its call.
              </p>
            </section>
            """,
            unsafe_allow_html=True,
        )

    importance_frame = pd.DataFrame(artifact.get("global_feature_importance", [])[:10])
    if not importance_frame.empty:
        st.markdown(
            """
            <section class="glass-note">
              <span class="note-kicker">Top signals</span>
              <h2>Strongest model-wide drivers</h2>
              <p>
                These are the features the current model leaned on most heavily across the training
                set, which helps anchor the scientific story in the presentation.
              </p>
            </section>
            """,
            unsafe_allow_html=True,
        )
        st.dataframe(importance_frame, use_container_width=True, hide_index=True)

    scores = pd.DataFrame(
        {
            "metric": ["accuracy", "precision", "recall", "f1", "roc_auc"],
            "value": [
                round(float(metrics.get(name, 0.0)), 4)
                for name in ["accuracy", "precision", "recall", "f1", "roc_auc"]
            ],
        }
    )
    st.dataframe(scores, use_container_width=True, hide_index=True)


def render_predict_view() -> None:
    st.markdown(render_scene_intro("Predict"), unsafe_allow_html=True)

    controls, context = st.columns([1.05, 0.95], gap="large")
    with controls:
        sample_name = st.selectbox("Load a demo molecule", list(SAMPLE_MOLECULES.keys()), index=0)
        use_demo = st.button("Use selected demo molecule")
        if use_demo:
            load_sample_into_state("single_smiles_input", sample_name)

        st.text_input("Enter a SMILES string", key="single_smiles_input")
        run_scan = st.button("Run molecule scan", type="primary")
        if run_scan:
            try:
                st.session_state.single_result = predict_single_smiles(st.session_state.single_smiles_input, ARTIFACT_PATH)
                st.session_state.single_error = None
            except Exception as exc:
                st.session_state.single_error = str(exc)
                st.session_state.single_result = None

    with context:
        st.markdown(render_sample_list(), unsafe_allow_html=True)
        st.markdown(
            """
            <section class="glass-note">
              <span class="note-kicker">Pitch move</span>
              <h2>How to narrate this screen</h2>
              <p>
                Start with the risk score, then immediately pivot to the feature drivers so judges
                see that the system is offering insight, not just a label.
              </p>
            </section>
            """,
            unsafe_allow_html=True,
        )

    if st.session_state.single_error:
        st.error(st.session_state.single_error)

    if st.session_state.single_result:
        # Stacked mode is FALSE here because we want the wide layout
        render_result_panel(st.session_state.single_result, "Live molecule scan", stacked_mode=False)
    else:
        st.markdown(
            render_empty_panel(
                "Awaiting a molecule",
                "Load a demo compound or paste your own SMILES string to activate the prediction deck.",
            ),
            unsafe_allow_html=True,
        )


def render_compare_view() -> None:
    st.markdown(render_scene_intro("Compare"), unsafe_allow_html=True)

    control_left, control_right = st.columns(2, gap="large")
    with control_left:
        preset_a = st.selectbox("Compound A preset", list(SAMPLE_MOLECULES.keys()), index=0)
        if st.button("Load preset A"):
            load_sample_into_state("compare_smiles_a", preset_a)
        st.text_input("Compound A SMILES", key="compare_smiles_a")

    with control_right:
        preset_b = st.selectbox("Compound B preset", list(SAMPLE_MOLECULES.keys()), index=1)
        if st.button("Load preset B"):
            load_sample_into_state("compare_smiles_b", preset_b)
        st.text_input("Compound B SMILES", key="compare_smiles_b")

    if st.button("Run side-by-side comparison", type="primary"):
        try:
            st.session_state.compare_result_a = predict_single_smiles(st.session_state.compare_smiles_a, ARTIFACT_PATH)
            st.session_state.compare_result_b = predict_single_smiles(st.session_state.compare_smiles_b, ARTIFACT_PATH)
            st.session_state.compare_error = None
        except Exception as exc:
            st.session_state.compare_error = str(exc)
            st.session_state.compare_result_a = None
            st.session_state.compare_result_b = None

    if st.session_state.compare_error:
        st.error(st.session_state.compare_error)

    if st.session_state.compare_result_a and st.session_state.compare_result_b:
        result_left, result_right = st.columns(2, gap="large")
        with result_left:
            # Turn on stacked_mode to avoid breaking the nesting limit!
            render_result_panel(st.session_state.compare_result_a, "Compound A", stacked_mode=True)
        with result_right:
             # Turn on stacked_mode to avoid breaking the nesting limit!
            render_result_panel(st.session_state.compare_result_b, "Compound B", stacked_mode=True)
    else:
        st.markdown(
            render_empty_panel(
                "Comparison chamber ready",
                "Load two molecules and run the comparison to turn this view into a side-by-side toxicity briefing.",
            ),
            unsafe_allow_html=True,
        )


def render_batch_view() -> None:
    st.markdown(render_scene_intro("Batch"), unsafe_allow_html=True)

    uploader_col, notes_col = st.columns([1.05, 0.95], gap="large")
    uploaded_file = None

    with uploader_col:
        uploaded_file = st.file_uploader("Upload a CSV containing a smiles column", type="csv")
        if uploaded_file is not None:
            preview = pd.read_csv(uploaded_file)
            st.dataframe(preview.head(), use_container_width=True)
            if st.button("Run batch screening", type="primary"):
                try:
                    uploaded_file.seek(0)
                    frame = pd.read_csv(uploaded_file)
                    st.session_state.batch_predictions = predict_batch_from_frame(frame, ARTIFACT_PATH)
                    st.session_state.batch_error = None
                except Exception as exc:
                    st.session_state.batch_predictions = None
                    st.session_state.batch_error = str(exc)

    with notes_col:
        st.markdown(
            """
            <section class="glass-note">
              <span class="note-kicker">Screening workflow</span>
              <h2>Use this view for scale</h2>
              <p>
                Judges usually understand single predictions quickly. This screen shows that the same
                core system can also work like a lightweight batch triage tool for multiple compounds.
              </p>
            </section>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(render_sample_list(), unsafe_allow_html=True)

    if st.session_state.batch_error:
        st.error(st.session_state.batch_error)

    if st.session_state.batch_predictions is not None:
        st.dataframe(st.session_state.batch_predictions, use_container_width=True)
        st.download_button(
            "Download screening results",
            data=st.session_state.batch_predictions.to_csv(index=False).encode("utf-8"),
            file_name="toxiscan_predictions.csv",
            mime="text/csv",
        )
    elif uploaded_file is None:
        st.markdown(
            render_empty_panel(
                "Waiting for a screening file",
                "Upload a CSV of SMILES strings to transform this scene into a batch triage dashboard.",
            ),
            unsafe_allow_html=True,
        )


def run_app() -> None:
    st.set_page_config(page_title="ToxiScan AI", page_icon="T", layout="wide", initial_sidebar_state="collapsed")
    initialize_state()

    # Button-based navigation (radio buttons broken on some Streamlit builds)
    if "active_scene" not in st.session_state:
        st.session_state.active_scene = "Overview"

    def set_scene(new_scene: str):
        st.session_state.active_scene = new_scene

    cols = st.columns(len(SCENE_ORDER))
    for col, label in zip(cols, SCENE_ORDER):
        col.button(
            label,
            key=f"nav_{label}",
            use_container_width=True,
            type="primary" if st.session_state.active_scene == label else "secondary",
            on_click=set_scene,
            args=(label,)
        )

    scene = st.session_state.active_scene
    mount_scene(scene)

    artifact = get_artifact() if ARTIFACT_PATH.exists() else None
    metadata = artifact.get("metadata", {}) if artifact else {}
    metrics = artifact.get("metrics", {}) if artifact else {}
    global_features = artifact.get("global_feature_importance", []) if artifact else []

    st.markdown(render_scene_header(scene, metadata, metrics, global_features), unsafe_allow_html=True)

    if artifact is None:
        st.warning(
            "No trained model artifact found yet. Train the model first with "
            "`python train_model.py --data-path data/raw/tox21.csv`."
        )
        st.stop()

    if scene == "Overview":
        render_overview(metadata, metrics, artifact)
    elif scene == "Predict":
        render_predict_view()
    elif scene == "Compare":
        render_compare_view()
    else:
        render_batch_view()