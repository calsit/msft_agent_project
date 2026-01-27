from __future__ import annotations

import os
import sys
import subprocess
from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent


def _guess_artifacts(outdir: Path, prefix: str) -> dict[str, Path]:
    return {
        "pdf": outdir / f"{prefix}_report.pdf",
        "md": outdir / f"{prefix}_report.md",
        "metrics": outdir / f"{prefix}_metrics.csv",
        "manifest": outdir / f"{prefix}_run_manifest.json",
        "decision": outdir / f"{prefix}_agent_decision.json",
        "summary": outdir / f"{prefix}_run_summary.json",
    }


def run_pipeline(
    mode: str,
    ticker: str,
    years: int,
    rebalance: str,
    outdir: str,
    prefix: str,
    api_key: str | None,
    model: str | None,
    temperature: float | None,
) -> tuple[int, str]:
    cmd = [
        sys.executable,
        "run_demo.py",
        "--mode",
        mode,
        "--ticker",
        ticker,
        "--years",
        str(years),
        "--rebalance",
        rebalance,
        "--outdir",
        outdir,
        "--prefix",
        prefix,
    ]

    env = os.environ.copy()
    if api_key:
        env["OPENAI_API_KEY"] = api_key.strip()
    if model:
        env["OPENAI_MODEL"] = model.strip()
    if temperature is not None:
        env["OPENAI_TEMPERATURE"] = str(temperature)

    proc = subprocess.run(
        cmd,
        cwd=str(PROJECT_ROOT),
        env=env,
        capture_output=True,
        text=True,
    )
    output = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    return proc.returncode, output


st.set_page_config(page_title="Trading Agent Demo", layout="wide")
st.title("AI Agent")
st.caption("Run backtest/agent and export Markdown + PDF report.")

# ===== Intro / Overview =====
with st.expander("What does this app do? (Overview)", expanded=True):
    st.markdown(
        """
This web app demonstrates a lightweight **AI trading agent** workflow for a single stock (e.g., **MSFT**):

1) Download historical market data (Yahoo Finance via `yfinance`)  
2) Compute technical indicators (e.g., Moving Average, RSI, MACD)  
3) (Optional) Ask an LLM to produce a **JSON decision** (e.g., target position / confidence / rationale)  
4) Run a backtest with a chosen **rebalance frequency** (daily / weekly / monthly) and transaction cost  
5) Export results as **Markdown + PDF report**, plus metrics and run manifests for reproducibility

**Goal:** Provide a clear, end-to-end pipeline that is easy to run and easy to grade/review.
"""
    )

with st.expander("Modes: Backtest vs Agent (LLM)", expanded=False):
    st.markdown(
        """
- **Backtest mode**  
  Uses only the rule-based signal pipeline (indicators -> position), then evaluates performance in a backtest.  
  No API key required.

- **Agent mode (LLM-assisted)**  
  Adds an LLM step that outputs a structured **JSON decision** (e.g., position/confidence/rationale).  
  Requires `OPENAI_API_KEY`.  
  This mode demonstrates how an agent can sit on top of a tool pipeline and make decisions in a constrained schema.
"""
    )

with st.expander("Outputs (saved to your output folder)", expanded=False):
    st.markdown(
        """
After each run, the app writes artifacts to `--outdir` (default: `outputs/`). Typical files include:

- `{prefix}_report.pdf` (final report)
- `{prefix}_report.md` (markdown version)
- `{prefix}_metrics.csv` (performance metrics)
- `{prefix}_run_manifest.json` (inputs, config, runtime info)
- `{prefix}_agent_decision.json` (agent mode only)

You can download the PDF/MD/CSV directly from the UI after a successful run.
"""
    )

with st.expander("Notes & limitations", expanded=False):
    st.markdown(
        """
- This is a **demo / coursework project**, not investment advice.
- Backtests are simplified and may not generalize out-of-sample.
- Market impact / slippage are not modeled (only a simple transaction cost).
- LLM outputs can vary across runs unless strict determinism is enforced.
"""
    )
# ===== End Intro / Overview =====

with st.sidebar:
    st.header("Run settings")

    mode_ui = st.selectbox(
        "Mode",
        options=["agent","backtest"],
        help="backtest: no LLM. agent: includes LLM decision step (requires API key).",
    )
    ticker = st.text_input("Ticker", value="MSFT")
    years = st.slider("Years of history", min_value=1, max_value=20, value=10)

    rebalance = st.selectbox("Rebalance", options=["daily", "weekly", "monthly"], index=1)

    outdir = st.text_input("Output folder", value="outputs")
    default_prefix = f"{ticker.lower()}_{rebalance}"
    prefix = st.text_input("Filename prefix", value=default_prefix)

    st.divider()
    st.subheader("LLM (only for agent mode)")
    api_key = st.text_input("OPENAI_API_KEY", type="password", value="")
    model = st.text_input("OPENAI_MODEL (optional)", value="gpt-4.1-mini")
    temperature = st.slider("OPENAI_TEMPERATURE", 0.0, 1.0, 0.2, 0.05)

    run_btn = st.button("Run", type="primary")

col1, col2 = st.columns([1, 1])

if run_btn:
    if mode_ui == "agent" and not api_key.strip():
        st.error("Agent mode requires an OPENAI_API_KEY.")
        st.stop()

    with st.spinner("Running..."):
        code, logs = run_pipeline(
            mode=mode_ui,
            ticker=ticker.strip().upper(),
            years=years,
            rebalance=rebalance,
            outdir=outdir.strip(),
            prefix=prefix.strip(),
            api_key=api_key if mode_ui == "agent" else None,
            model=model if mode_ui == "agent" else None,
            temperature=temperature if mode_ui == "agent" else None,
        )

    if code == 0:
        st.success("Run OK.")
    else:
        st.error(f"Run failed (exit code={code}). See logs.")

    with col1:
        st.subheader("Logs")
        st.text_area("stdout/stderr", value=logs, height=420)

    with col2:
        st.subheader("Artifacts")
        outdir_path = (PROJECT_ROOT / outdir).resolve()
        st.write("Output folder:", str(outdir_path))

        artifacts = _guess_artifacts(outdir_path, prefix)

        for k, p in artifacts.items():
            if p.exists():
                st.write(f"✅ {k}: {p.name}")
            else:
                st.write(f"— {k}: (not found)")

        pdf_path = artifacts["pdf"]
        if pdf_path.exists():
            st.download_button(
                "Download PDF report",
                data=pdf_path.read_bytes(),
                file_name=pdf_path.name,
                mime="application/pdf",
            )

        md_path = artifacts["md"]
        if md_path.exists():
            st.download_button(
                "Download Markdown report",
                data=md_path.read_bytes(),
                file_name=md_path.name,
                mime="text/markdown",
            )

        metrics_path = artifacts["metrics"]
        if metrics_path.exists():
            st.download_button(
                "Download metrics.csv",
                data=metrics_path.read_bytes(),
                file_name=metrics_path.name,
                mime="text/csv",
            )
            try:
                df = pd.read_csv(metrics_path)
                st.subheader("metrics.csv preview")
                st.dataframe(df, use_container_width=True)
            except Exception:
                pass
