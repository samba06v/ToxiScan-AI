from __future__ import annotations

from html import escape

import streamlit as st


SCENE_ORDER = ["Overview", "Predict", "Compare", "Batch"]

SCENES = {
    "Overview": {
        "eyebrow": "Mission Deck",
        "headline": "ToxiScan AI",
        "subtitle": "An explainable toxicity cockpit for faster molecule triage, cleaner storytelling, and hackathon-grade visual impact.",
        "page_title": "Control the full screening story",
        "page_copy": "Explore the model, dataset scale, and the chemistry signals it learns before diving into live prediction.",
        "bg_start": "#06111b",
        "bg_mid": "#10243c",
        "bg_end": "#050b14",
        "surface": "rgba(9, 16, 28, 0.72)",
        "surface_soft": "rgba(10, 22, 36, 0.52)",
        "line": "rgba(132, 202, 255, 0.22)",
        "text": "#f4f7fb",
        "muted": "#93a9c1",
        "accent": "#7ce3f4",
        "accent_alt": "#b7ff7a",
        "accent_glow": "rgba(124, 227, 244, 0.22)",
    },
    "Predict": {
        "eyebrow": "Compound Lens",
        "headline": "Single Molecule Scan",
        "subtitle": "Focus on one compound at a time and surface its risk profile in an immersive lab-style interface.",
        "page_title": "Probe a single candidate in detail",
        "page_copy": "Use a SMILES string to generate toxicity risk, confidence, and molecular drivers in one compact view.",
        "bg_start": "#170d0b",
        "bg_mid": "#3f2118",
        "bg_end": "#120809",
        "surface": "rgba(28, 12, 10, 0.72)",
        "surface_soft": "rgba(47, 17, 11, 0.5)",
        "line": "rgba(255, 174, 132, 0.22)",
        "text": "#fff7f3",
        "muted": "#d8b7a7",
        "accent": "#ff8d66",
        "accent_alt": "#ffd166",
        "accent_glow": "rgba(255, 141, 102, 0.24)",
    },
    "Compare": {
        "eyebrow": "Twin Lab",
        "headline": "Dual Compound Comparison",
        "subtitle": "Put two molecules side by side and contrast their structural signals, risk scores, and learned drivers.",
        "page_title": "Watch two candidates diverge",
        "page_copy": "This scene is tuned for judge demos where you want to talk through why one compound looks safer than another.",
        "bg_start": "#071414",
        "bg_mid": "#123033",
        "bg_end": "#071012",
        "surface": "rgba(8, 22, 24, 0.72)",
        "surface_soft": "rgba(8, 34, 36, 0.5)",
        "line": "rgba(125, 241, 228, 0.2)",
        "text": "#effcf9",
        "muted": "#9bc7c1",
        "accent": "#65f1d7",
        "accent_alt": "#ff9f68",
        "accent_glow": "rgba(101, 241, 215, 0.2)",
    },
    "Batch": {
        "eyebrow": "Screening Orbit",
        "headline": "Batch Molecule Screening",
        "subtitle": "Shift from a single candidate to a screening workflow with a darker data-heavy visual language.",
        "page_title": "Score a whole file in one pass",
        "page_copy": "Upload a CSV of SMILES strings to simulate a mini high-throughput screening pipeline inside the hackathon demo.",
        "bg_start": "#090d1e",
        "bg_mid": "#1a2551",
        "bg_end": "#080b16",
        "surface": "rgba(11, 14, 36, 0.74)",
        "surface_soft": "rgba(15, 20, 48, 0.52)",
        "line": "rgba(144, 170, 255, 0.24)",
        "text": "#f4f6ff",
        "muted": "#9faed8",
        "accent": "#8da1ff",
        "accent_alt": "#72d6ff",
        "accent_glow": "rgba(141, 161, 255, 0.22)",
    },
}

SHAPE_LAYOUTS = {
    "Overview": [
        {"kind": "capsule", "top": "8%", "left": "6%", "width": "240px", "height": "86px", "rotate": "-18deg", "depth": "0.10", "a": "#7ce3f4", "b": "#3556d6", "glow": "rgba(124, 227, 244, 0.30)", "duration": "11s"},
        {"kind": "tablet", "top": "18%", "right": "10%", "width": "132px", "height": "132px", "rotate": "12deg", "depth": "0.08", "a": "#b7ff7a", "b": "#3fbf93", "glow": "rgba(183, 255, 122, 0.28)", "duration": "13s"},
        {"kind": "slab", "bottom": "16%", "left": "14%", "width": "210px", "height": "210px", "rotate": "-14deg", "depth": "0.06", "a": "#112c41", "b": "#1b4c7c", "glow": "rgba(74, 170, 255, 0.18)", "duration": "16s"},
        {"kind": "capsule", "bottom": "10%", "right": "8%", "width": "220px", "height": "78px", "rotate": "22deg", "depth": "0.12", "a": "#ff8d66", "b": "#f04f78", "glow": "rgba(255, 141, 102, 0.24)", "duration": "15s"},
    ],
    "Predict": [
        {"kind": "capsule", "top": "10%", "left": "8%", "width": "256px", "height": "92px", "rotate": "-16deg", "depth": "0.11", "a": "#ff8d66", "b": "#ffcb77", "glow": "rgba(255, 141, 102, 0.30)", "duration": "10s"},
        {"kind": "tablet", "top": "22%", "right": "12%", "width": "150px", "height": "150px", "rotate": "8deg", "depth": "0.09", "a": "#ffd166", "b": "#ff7f50", "glow": "rgba(255, 209, 102, 0.24)", "duration": "12s"},
        {"kind": "slab", "bottom": "14%", "left": "12%", "width": "190px", "height": "190px", "rotate": "-10deg", "depth": "0.07", "a": "#3e1f17", "b": "#7d3025", "glow": "rgba(255, 141, 102, 0.16)", "duration": "16s"},
        {"kind": "capsule", "bottom": "12%", "right": "7%", "width": "228px", "height": "82px", "rotate": "18deg", "depth": "0.13", "a": "#ffc36f", "b": "#f95738", "glow": "rgba(255, 195, 111, 0.24)", "duration": "14s"},
    ],
    "Compare": [
        {"kind": "capsule", "top": "9%", "left": "5%", "width": "248px", "height": "84px", "rotate": "-12deg", "depth": "0.09", "a": "#65f1d7", "b": "#158f8b", "glow": "rgba(101, 241, 215, 0.28)", "duration": "11s"},
        {"kind": "tablet", "top": "18%", "right": "11%", "width": "136px", "height": "136px", "rotate": "10deg", "depth": "0.10", "a": "#ffb067", "b": "#ff7262", "glow": "rgba(255, 176, 103, 0.24)", "duration": "13s"},
        {"kind": "slab", "bottom": "15%", "left": "13%", "width": "214px", "height": "214px", "rotate": "-16deg", "depth": "0.08", "a": "#123337", "b": "#225865", "glow": "rgba(101, 241, 215, 0.18)", "duration": "17s"},
        {"kind": "capsule", "bottom": "11%", "right": "6%", "width": "238px", "height": "86px", "rotate": "20deg", "depth": "0.12", "a": "#67d7ff", "b": "#7c6bff", "glow": "rgba(103, 215, 255, 0.24)", "duration": "15s"},
    ],
    "Batch": [
        {"kind": "capsule", "top": "8%", "left": "6%", "width": "245px", "height": "84px", "rotate": "-18deg", "depth": "0.10", "a": "#8da1ff", "b": "#5038d1", "glow": "rgba(141, 161, 255, 0.30)", "duration": "12s"},
        {"kind": "tablet", "top": "24%", "right": "10%", "width": "145px", "height": "145px", "rotate": "12deg", "depth": "0.09", "a": "#72d6ff", "b": "#4e7cff", "glow": "rgba(114, 214, 255, 0.24)", "duration": "13s"},
        {"kind": "slab", "bottom": "14%", "left": "11%", "width": "200px", "height": "200px", "rotate": "-11deg", "depth": "0.07", "a": "#172149", "b": "#223069", "glow": "rgba(141, 161, 255, 0.18)", "duration": "16s"},
        {"kind": "capsule", "bottom": "11%", "right": "7%", "width": "230px", "height": "82px", "rotate": "19deg", "depth": "0.12", "a": "#88a4ff", "b": "#72d6ff", "glow": "rgba(136, 164, 255, 0.24)", "duration": "15s"},
    ],
}


def mount_scene(scene_key: str) -> None:
    theme = SCENES[scene_key]
    st.html(
        f"""
        <style>{_build_css(theme)}</style>
        <div class="toxiscan-stage" aria-hidden="true">
          {_build_backdrop(scene_key)}
        </div>
        """
    )


def render_scene_header(scene_key: str, metadata: dict, metrics: dict, global_features: list[dict]) -> str:
    scene = SCENES[scene_key]
    top_features = [item["feature"] for item in global_features[:5]]
    feature_markup = "".join(
        f"<span class='feature-pill'>{escape(feature)}</span>" for feature in top_features
    ) or "<span class='feature-pill'>Awaiting feature importances</span>"

    model_name = escape(str(metadata.get("model_name", "Not trained")).replace("_", " ").title())
    backend = escape(str(metadata.get("feature_backend", "pending")).replace("_", " ").title())
    compounds = f"{int(metadata.get('num_samples', 0)):,}" if metadata.get("num_samples") else "0"
    roc_auc = _format_metric(metrics.get("roc_auc"))
    accuracy = _format_metric(metrics.get("accuracy"))
    positive_rate = metadata.get("positive_rate", 0.0)

    return f"""
    <section class="scene-hero">
      <div class="scene-hero-copy">
        <span class="scene-eyebrow">{escape(scene["eyebrow"])}</span>
        <h1>{escape(scene["headline"])}</h1>
        <p>{escape(scene["subtitle"])}</p>
        <div class="scene-chip-row">
          <span class="hero-chip">{model_name}</span>
          <span class="hero-chip">{backend}</span>
          <span class="hero-chip">{compounds} compounds</span>
        </div>
      </div>
      <div class="scene-hero-stats">
        <div class="scene-stat-card">
          <span>ROC-AUC</span>
          <strong>{roc_auc}</strong>
        </div>
        <div class="scene-stat-card">
          <span>Accuracy</span>
          <strong>{accuracy}</strong>
        </div>
        <div class="scene-stat-card">
          <span>Positive Rate</span>
          <strong>{positive_rate * 100:.1f}%</strong>
        </div>
        <div class="scene-stat-card wide">
          <span>Top learned signals</span>
          <div class="feature-cloud">{feature_markup}</div>
        </div>
      </div>
    </section>
    """


def render_scene_intro(scene_key: str) -> str:
    scene = SCENES[scene_key]
    return f"""
    <section class="glass-note">
      <span class="note-kicker">{escape(scene["eyebrow"])}</span>
      <h2>{escape(scene["page_title"])}</h2>
      <p>{escape(scene["page_copy"])}</p>
    </section>
    """


def render_empty_panel(title: str, body: str) -> str:
    return f"""
    <section class="empty-panel">
      <h3>{escape(title)}</h3>
      <p>{escape(body)}</p>
    </section>
    """


def render_explanation_bars(explanations: list[dict]) -> str:
    if not explanations:
        return render_empty_panel("No explanation available yet", "Run a prediction to see the strongest molecular drivers.")

    max_contribution = max(abs(float(item["contribution"])) for item in explanations) or 1.0
    rows = []
    for item in explanations[:8]:
        feature = escape(str(item["feature"]))
        contribution = float(item["contribution"])
        direction = "risk-up" if contribution >= 0 else "risk-down"
        width = max(8.0, abs(contribution) / max_contribution * 100.0)
        label = f"{contribution:+.3f}"
        
        rows.append(
            f'<div class="explain-row"><div class="explain-meta"><span>{feature}</span><strong>{label}</strong></div><div class="explain-track"><div class="explain-fill {direction}" style="width:{width:.1f}%"></div></div></div>'
        )
    return "<section class='glass-note'><h3>Molecular drivers</h3>" + "".join(rows) + "</section>"


def render_sample_list() -> str:
    return """
    <section class="glass-note sample-note">
      <span class="note-kicker">Demo molecules</span>
      <div class="sample-pill-row">
        <span class="feature-pill">Aspirin</span>
        <span class="feature-pill">Caffeine</span>
        <span class="feature-pill">Ibuprofen</span>
        <span class="feature-pill">Acetaminophen</span>
      </div>
      <p>Keep one familiar medicine and one more complex scaffold ready during your live demo.</p>
    </section>
    """


def _format_metric(value) -> str:
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return "N/A"
    if numeric != numeric:
        return "N/A"
    return f"{numeric:.3f}"


def _build_backdrop(scene_key: str) -> str:
    shapes = "".join(_shape_markup(shape) for shape in SHAPE_LAYOUTS[scene_key])
    slug = scene_key.lower()
    return f"""
    <div class="scene-backdrop scene-{slug}">
      <div class="scene-gradient"></div>
      <div class="scene-grid"></div>
      <div class="scene-noise"></div>
      <div class="scene-orb orb-a"></div>
      <div class="scene-orb orb-b"></div>
      <div class="scene-beam beam-a"></div>
      <div class="scene-beam beam-b"></div>
      {shapes}
      <div class="scene-floor"></div>
      <div class="scene-vignette"></div>
    </div>
    """


def _shape_markup(shape: dict) -> str:
    position_bits = []
    for key in ["top", "right", "bottom", "left", "width", "height"]:
        if key in shape:
            position_bits.append(f"{key}:{shape[key]}")
    position_bits.extend(
        [
            f"--shape-a:{shape['a']}",
            f"--shape-b:{shape['b']}",
            f"--shape-glow:{shape['glow']}",
            f"--float-duration:{shape['duration']}",
        ]
    )
    style = ";".join(position_bits)
    return (
        f"<div class='float-shape {shape['kind']}' data-depth='{shape['depth']}' "
        f"data-rotate='{shape['rotate']}' style='{style}'>"
        "<span class='shape-core'></span></div>"
    )


def _build_css(theme: dict) -> str:
    return f"""
    :root {{
      --scene-bg-start: {theme["bg_start"]};
      --scene-bg-mid: {theme["bg_mid"]};
      --scene-bg-end: {theme["bg_end"]};
      --scene-surface: {theme["surface"]};
      --scene-surface-soft: {theme["surface_soft"]};
      --scene-line: {theme["line"]};
      --scene-text: {theme["text"]};
      --scene-muted: {theme["muted"]};
      --scene-accent: {theme["accent"]};
      --scene-accent-alt: {theme["accent_alt"]};
      --scene-glow: {theme["accent_glow"]};
      --scene-shadow: rgba(0, 0, 0, 0.44);
      --scene-shadow-soft: rgba(0, 0, 0, 0.24);
    }}

    html, body, .stApp, [data-testid="stAppViewContainer"], section.main {{
      background:
        radial-gradient(circle at 14% 18%, var(--scene-glow), transparent 28%),
        radial-gradient(circle at 86% 12%, rgba(255,255,255,0.08), transparent 22%),
        linear-gradient(145deg, var(--scene-bg-start), var(--scene-bg-mid) 48%, var(--scene-bg-end)) !important;
      color: var(--scene-text);
    }}

    html, body, [class*="st-"], .stApp {{
      font-family: "Aptos Display", "Segoe UI Variable Display", "Aptos", "Trebuchet MS", sans-serif;
    }}

    html {{
      scroll-behavior: smooth;
    }}

    body {{
      overflow-x: hidden;
      color: var(--scene-text);
    }}

    .stApp {{
      background: transparent !important;
      color: var(--scene-text);
      position: relative;
      min-height: 100vh;
    }}

    [data-testid="stAppViewContainer"] {{
      background: transparent !important;
      position: relative;
      overflow: hidden;
      isolation: isolate;
    }}

    section.main,
    [data-testid="stMain"] {{
      background: transparent !important;
      position: relative;
      z-index: 2;
    }}

    [data-testid="stHeader"] {{
      background: transparent !important;
      border: none;
      backdrop-filter: none;
      pointer-events: none; /* FIX: Disable clicks on invisible header */
    }}

    [data-testid="stToolbar"] {{
      right: 1rem;
      top: 0.85rem;
      z-index: 8;
      pointer-events: auto; /* Re-enable clicks just for the toolbar buttons if needed */
    }}

    [data-testid="stMainBlockContainer"],
    .block-container {{
      position: relative;
      z-index: 3;
      max-width: 1240px;
      padding-top: 1.35rem;
      padding-bottom: 3.8rem;
      animation: toxiscan-rise 650ms ease-out both;
    }}

    .toxiscan-stage {{
      position: fixed;
      inset: 0;
      pointer-events: none;
      z-index: 0;
      overflow: hidden;
      perspective: 1200px;
      transform-style: preserve-3d;
    }}

    .scene-backdrop {{
      position: absolute;
      inset: 0;
      overflow: hidden;
    }}

    .scene-gradient,
    .scene-grid {{
      position: absolute;
      inset: 0;
    }}

    .scene-gradient {{
      background:
        radial-gradient(circle at 18% 24%, rgba(255,255,255,0.08), transparent 16%),
        radial-gradient(circle at 82% 16%, rgba(255,255,255,0.05), transparent 12%),
        linear-gradient(140deg, rgba(255,255,255,0.02), transparent 26%, rgba(255,255,255,0.04) 58%, transparent 72%);
      opacity: 0.65;
    }}

    .scene-grid {{
      inset: -8%;
      background-image:
        linear-gradient(rgba(255,255,255,0.05) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,0.05) 1px, transparent 1px);
      background-size: 68px 68px;
      mask-image: radial-gradient(circle at center, rgba(0,0,0,0.9), transparent 78%);
      opacity: 0.16;
      transform: rotate(-7deg) scale(1.12);
      animation: toxiscan-grid-drift 24s linear infinite;
    }}

    .scene-noise,
    .scene-vignette {{
      position: absolute;
      inset: 0;
      pointer-events: none;
    }}

    .scene-noise {{
      background-image:
        radial-gradient(rgba(255,255,255,0.06) 0.7px, transparent 0.7px),
        radial-gradient(rgba(255,255,255,0.03) 0.6px, transparent 0.6px);
      background-size: 28px 28px, 20px 20px;
      background-position: 0 0, 11px 9px;
      opacity: 0.08;
      mix-blend-mode: screen;
    }}

    .scene-vignette {{
      background:
        radial-gradient(circle at center, transparent 38%, rgba(0,0,0,0.18) 68%, rgba(0,0,0,0.40) 100%);
    }}

    .scene-orb,
    .scene-beam,
    .scene-floor {{
      position: absolute;
      pointer-events: none;
    }}

    .scene-orb {{
      width: 28rem;
      height: 28rem;
      border-radius: 50%;
      background: radial-gradient(circle, var(--scene-glow), transparent 68%);
      filter: blur(6px);
      opacity: 0.9;
      animation: toxiscan-orb-pulse 10s ease-in-out infinite alternate;
    }}

    .orb-a {{
      top: -10rem;
      left: -6rem;
    }}

    .orb-b {{
      right: -8rem;
      bottom: -12rem;
    }}

    .scene-beam {{
      width: 24rem;
      height: 24rem;
      background: linear-gradient(180deg, rgba(255,255,255,0.16), transparent 65%);
      opacity: 0.16;
      filter: blur(12px);
      animation: toxiscan-beam-shift 14s ease-in-out infinite alternate;
    }}

    .beam-a {{
      top: -8rem;
      right: 16%;
      transform: rotate(28deg);
    }}

    .beam-b {{
      bottom: -6rem;
      left: 10%;
      transform: rotate(-22deg);
    }}

    .scene-floor {{
      left: 10%;
      right: 10%;
      bottom: -18%;
      height: 36%;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(255,255,255,0.14), transparent 64%);
      filter: blur(16px);
      opacity: 0.42;
    }}

    .float-shape {{
      position: absolute;
      transform-style: preserve-3d;
      transition: transform 220ms ease-out;
      will-change: transform;
      animation: toxiscan-shape-drift 18s ease-in-out infinite alternate;
    }}

    .shape-core {{
      display: block;
      width: 100%;
      height: 100%;
      position: relative;
      border: 1px solid rgba(255,255,255,0.28);
      box-shadow:
        inset 0 1px 0 rgba(255,255,255,0.26),
        0 26px 64px var(--shape-glow),
        0 8px 28px rgba(0,0,0,0.28);
      background: linear-gradient(135deg, var(--shape-a), var(--shape-b));
      animation: toxiscan-float var(--float-duration) ease-in-out infinite alternate;
      transform: translateZ(0);
    }}

    .capsule .shape-core {{
      border-radius: 999px;
    }}

    .capsule .shape-core::before {{
      content: "";
      position: absolute;
      inset: 0;
      border-radius: inherit;
      background:
        linear-gradient(90deg, transparent 48%, rgba(255,255,255,0.22) 49%, rgba(255,255,255,0.08) 51%, transparent 52%),
        radial-gradient(circle at 28% 28%, rgba(255,255,255,0.42), transparent 36%);
    }}

    .tablet .shape-core {{
      border-radius: 50%;
      background: radial-gradient(circle at 35% 30%, var(--shape-b), var(--shape-a) 72%);
    }}

    .tablet .shape-core::before {{
      content: "";
      position: absolute;
      inset: 24% 18%;
      border-radius: 999px;
      background: rgba(255,255,255,0.16);
      filter: blur(1px);
    }}

    .slab .shape-core {{
      border-radius: 30px;
      background:
        linear-gradient(180deg, rgba(255,255,255,0.12), transparent 24%),
        linear-gradient(135deg, var(--shape-a), var(--shape-b));
      backdrop-filter: blur(16px);
    }}

    .slab .shape-core::before {{
      content: "";
      position: absolute;
      inset: 14px;
      border-radius: 18px;
      border: 1px solid rgba(255,255,255,0.18);
      background:
        repeating-linear-gradient(
          90deg,
          rgba(255,255,255,0.10),
          rgba(255,255,255,0.10) 1px,
          transparent 1px,
          transparent 22px
        );
    }}

    @keyframes toxiscan-float {{
      0% {{ transform: translateY(0px) rotate(0deg); }}
      100% {{ transform: translateY(-20px) rotate(3deg); }}
    }}

    @keyframes toxiscan-shape-drift {{
      0% {{ translate: 0 0; }}
      100% {{ translate: 0 -18px; }}
    }}

    @keyframes toxiscan-grid-drift {{
      0% {{ transform: rotate(-7deg) scale(1.12) translate3d(0, 0, 0); }}
      100% {{ transform: rotate(-7deg) scale(1.12) translate3d(18px, -26px, 0); }}
    }}

    @keyframes toxiscan-orb-pulse {{
      0% {{ transform: scale(0.96); opacity: 0.64; }}
      100% {{ transform: scale(1.08); opacity: 0.95; }}
    }}

    @keyframes toxiscan-beam-shift {{
      0% {{ opacity: 0.08; transform: rotate(24deg) translateY(0); }}
      100% {{ opacity: 0.2; transform: rotate(30deg) translateY(-18px); }}
    }}

    @keyframes toxiscan-rise {{
      0% {{ opacity: 0; transform: translateY(20px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}

    .scene-hero,
    .glass-note,
    .empty-panel {{
      position: relative;
      border-radius: 30px;
      padding: 1.4rem 1.5rem;
      background: linear-gradient(180deg, var(--scene-surface), var(--scene-surface-soft));
      border: 1px solid var(--scene-line);
      box-shadow: 0 26px 60px var(--scene-shadow);
      backdrop-filter: blur(22px);
      overflow: hidden;
      isolation: isolate;
    }}

    .scene-hero {{
      display: grid;
      grid-template-columns: minmax(0, 1.35fr) minmax(290px, 0.95fr);
      gap: 1.25rem;
      padding: 1.8rem 1.9rem 1.95rem;
      margin-bottom: 1.1rem;
      animation: toxiscan-rise 520ms ease-out both;
    }}

    .scene-hero::after,
    .glass-note::after,
    .empty-panel::after {{
      content: "";
      position: absolute;
      inset: auto -10% -36% auto;
      width: 18rem;
      height: 18rem;
      border-radius: 50%;
      background: radial-gradient(circle, var(--scene-glow), transparent 72%);
      opacity: 0.78;
    }}

    .scene-eyebrow,
    .note-kicker {{
      display: inline-flex;
      align-items: center;
      gap: 0.4rem;
      padding: 0.35rem 0.8rem;
      border-radius: 999px;
      background: rgba(255,255,255,0.08);
      border: 1px solid rgba(255,255,255,0.12);
      color: var(--scene-accent-alt);
      font-size: 0.78rem;
      letter-spacing: 0.12em;
      text-transform: uppercase;
    }}

    .scene-hero h1,
    .glass-note h2,
    .empty-panel h3 {{
      color: var(--scene-text);
      margin: 0.9rem 0 0.45rem;
      line-height: 0.98;
      text-wrap: balance;
    }}

    .scene-hero h1 {{
      font-size: clamp(2.3rem, 5vw, 4.4rem);
      letter-spacing: -0.05em;
      max-width: 10ch;
    }}

    .scene-hero p,
    .glass-note p,
    .empty-panel p {{
      color: var(--scene-muted);
      font-size: 1rem;
      line-height: 1.65;
      margin-bottom: 0;
    }}

    .scene-chip-row,
    .sample-pill-row,
    .feature-cloud {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.6rem;
      margin-top: 1rem;
    }}

    .hero-chip,
    .feature-pill {{
      display: inline-flex;
      align-items: center;
      padding: 0.45rem 0.8rem;
      border-radius: 999px;
      background: rgba(255,255,255,0.08);
      border: 1px solid rgba(255,255,255,0.12);
      color: var(--scene-text);
      font-size: 0.88rem;
    }}

    .scene-hero-stats {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 0.9rem;
      align-content: start;
    }}

    .scene-stat-card {{
      border-radius: 24px;
      padding: 1rem 1.05rem;
      background: rgba(255,255,255,0.05);
      border: 1px solid rgba(255,255,255,0.10);
      backdrop-filter: blur(14px);
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.08);
    }}

    .scene-stat-card.wide {{
      grid-column: 1 / -1;
    }}

    .scene-stat-card span {{
      display: block;
      color: var(--scene-muted);
      font-size: 0.8rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      margin-bottom: 0.45rem;
    }}

    .scene-stat-card strong {{
      color: var(--scene-text);
      font-size: 1.8rem;
      line-height: 1;
      font-weight: 700;
    }}

    .glass-note h3 {{
      margin: 0.2rem 0 1rem;
      color: var(--scene-text);
      font-size: 1.1rem;
    }}

    .empty-panel {{
      min-height: 15rem;
      display: flex;
      flex-direction: column;
      justify-content: center;
      text-align: center;
      margin-top: 0.25rem;
    }}

    div[data-testid="stHorizontalBlock"] > div,
    div[data-testid="stVerticalBlock"] > div,
    div[data-testid="element-container"] {{
      position: relative;
      z-index: 2;
    }}

    .explain-row {{
      margin-top: 0.85rem;
    }}

    .explain-meta {{
      display: flex;
      justify-content: space-between;
      gap: 1rem;
      color: var(--scene-text);
      font-size: 0.92rem;
      margin-bottom: 0.35rem;
    }}

    .explain-meta strong {{
      color: var(--scene-accent-alt);
      font-weight: 700;
    }}

    .explain-track {{
      height: 0.7rem;
      border-radius: 999px;
      background: rgba(255,255,255,0.08);
      overflow: hidden;
      border: 1px solid rgba(255,255,255,0.08);
    }}

    .explain-fill {{
      height: 100%;
      border-radius: inherit;
      box-shadow: 0 0 24px rgba(255,255,255,0.08);
    }}

    .explain-fill.risk-up {{
      background: linear-gradient(90deg, var(--scene-accent), var(--scene-accent-alt));
    }}

    .explain-fill.risk-down {{
      background: linear-gradient(90deg, rgba(120,255,194,0.9), rgba(94,196,255,0.9));
    }}

    .sample-note {{
      margin-top: 0.75rem;
    }}

    .stAlert {{
      border-radius: 22px;
      border: 1px solid var(--scene-line);
      backdrop-filter: blur(14px);
      background: linear-gradient(180deg, var(--scene-surface), var(--scene-surface-soft));
      color: var(--scene-text);
    }}

    .stCodeBlock,
    .stCode {{
      border-radius: 22px;
    }}

    div[data-testid="stMetric"] {{
      background: linear-gradient(180deg, var(--scene-surface), var(--scene-surface-soft));
      border: 1px solid var(--scene-line);
      border-radius: 24px;
      padding: 1rem 1.2rem;
      box-shadow: 0 22px 48px var(--scene-shadow-soft);
      backdrop-filter: blur(16px);
    }}

    div[data-testid="stMetricLabel"] p,
    div[data-testid="stMetricValue"] {{
      color: var(--scene-text);
    }}

    div[data-testid="stMetricDelta"] {{
      color: var(--scene-accent-alt);
    }}

    div.row-widget.stRadio > div,
    div[data-testid="stRadio"] > div {{
      flex-direction: row;
      gap: 0.55rem;
      padding: 0.45rem;
      margin-bottom: 1rem;
      border-radius: 999px;
      background: rgba(255,255,255,0.05);
      border: 1px solid var(--scene-line);
      backdrop-filter: blur(16px);
    }}

    div.row-widget.stRadio label,
    div[data-testid="stRadio"] label {{
      border-radius: 999px;
      padding: 0.2rem 0.35rem;
      transition: all 150ms ease;
    }}

    div.row-widget.stRadio label p,
    div[data-testid="stRadio"] label p {{
      color: var(--scene-text);
      font-weight: 600;
      font-size: 0.92rem;
      padding: 0.45rem 0.85rem 0.48rem;
    }}

    div.row-widget.stRadio label:has(input:checked),
    div[data-testid="stRadio"] label:has(input:checked) {{
      background: linear-gradient(135deg, var(--scene-accent), var(--scene-accent-alt));
      box-shadow: 0 14px 24px var(--scene-glow);
    }}

    div.row-widget.stRadio label:has(input:checked) p,
    div[data-testid="stRadio"] label:has(input:checked) p {{
      color: #081019;
    }}

    div[data-testid="stTextInput"] label,
    div[data-testid="stSelectbox"] label,
    div[data-testid="stFileUploader"] label,
    div[data-testid="stMarkdownContainer"] p,
    div[data-testid="stMarkdownContainer"] li,
    div[data-testid="stMarkdownContainer"] span,
    div[data-testid="stCaptionContainer"] {{
      color: var(--scene-text);
    }}

    div[data-testid="stTextInput"] input,
    div[data-baseweb="select"] > div,
    div[data-testid="stFileUploader"] section {{
      border-radius: 20px;
      border: 1px solid var(--scene-line);
      background: rgba(255,255,255,0.06);
      color: var(--scene-text);
      backdrop-filter: blur(14px);
      box-shadow: 0 18px 40px rgba(0,0,0,0.16);
    }}

    div[data-testid="stTextInput"] input {{
      min-height: 3.1rem;
      padding-left: 1rem;
      color: var(--scene-text);
    }}

    div[data-testid="stTextInput"] input::placeholder {{
      color: var(--scene-muted);
    }}

    div[data-testid="stFileUploader"] section {{
      padding: 0.55rem 0.7rem;
      border-style: dashed;
    }}

    .stButton > button,
    .stDownloadButton > button {{
      border: none;
      border-radius: 999px;
      min-height: 3rem;
      padding: 0.75rem 1.25rem;
      font-weight: 700;
      color: #09111b;
      background: linear-gradient(135deg, var(--scene-accent), var(--scene-accent-alt));
      box-shadow: 0 16px 30px var(--scene-glow);
      transition: transform 160ms ease, filter 160ms ease, box-shadow 160ms ease;
    }}

    .stButton > button:hover,
    .stDownloadButton > button:hover {{
      filter: brightness(1.05);
      transform: translateY(-2px);
      box-shadow: 0 20px 34px var(--scene-glow);
    }}

    div[data-testid="stDataFrame"],
    div[data-testid="stTable"] {{
      border-radius: 24px;
      overflow: hidden;
      border: 1px solid var(--scene-line);
      box-shadow: 0 22px 48px var(--scene-shadow-soft);
      background: rgba(7, 14, 24, 0.55);
    }}

    [data-testid="stProgressBar"] > div > div {{
      background: linear-gradient(90deg, var(--scene-accent), var(--scene-accent-alt));
    }}

    ::selection {{
      background: rgba(255,255,255,0.18);
      color: var(--scene-text);
    }}

    /* --- INVISIBLE SHIELD FIX --- */
    div[data-testid="stHorizontalBlock"] {{
      position: relative;
      z-index: 999 !important;
    }}

    .stButton, div[data-testid="stFormSubmitButton"] {{
      position: relative;
      z-index: 999 !important;
    }}
    /* ---------------------------- */

    @media (max-width: 980px) {{
      [data-testid="stMainBlockContainer"],
      .block-container {{
        padding-top: 1rem;
      }}

      .scene-hero {{
        grid-template-columns: 1fr;
        padding: 1.35rem 1.3rem 1.5rem;
      }}

      .scene-hero h1 {{
        max-width: none;
      }}

      .scene-stat-card strong {{
        font-size: 1.5rem;
      }}

      .float-shape {{
        opacity: 0.88;
      }}
    }}
    """