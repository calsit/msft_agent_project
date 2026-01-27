# msft_agent_project
<a id="top"></a>

LLM-assisted technical trading agent + backtest + PDF report generator (example: MSFT).

<p>
  <a href="#quickstart">Quickstart</a> ·
  <a href="#configuration">Configuration</a> ·
  <a href="#usage">Usage</a> ·
  <a href="#outputs-and-reproducibility">Outputs</a> ·
  <a href="#repository-structure">Structure</a> ·
  <a href="#notes-and-limitations">Notes</a> ·
  <a href="#troubleshooting">Troubleshooting</a>
</p>

This project provides:
- Market data download (yfinance)
- Technical signal calculation (e.g., MA/RSI/MACD)
- A lightweight agent loop (LLM JSON decision)
- A backtest pipeline (weekly rebalance, transaction cost)
- A report pipeline that exports both markdown and PDF artifacts

---

## Table of contents

<details>
<summary><strong>Click to toggle Table of Contents</strong></summary>

- [Quickstart](#quickstart)
- [Configuration](#configuration)
- [Usage](#usage)
- [Outputs and reproducibility](#outputs-and-reproducibility)
- [Repository structure](#repository-structure)
- [Notes and limitations](#notes-and-limitations)
- [Troubleshooting](#troubleshooting)

</details>
---

## Quickstart

Prerequisites:
- Python 3.9+
- An OpenAI API key (stored locally, not committed)

1) Create and activate an environment (recommended)

Example (conda):
- conda create -n msft-agent python=3.10 -y
- conda activate msft-agent

2) Install dependencies

```bash
pip install -r requirements.txt
```

3) Enter API for your local env file
- API.env

4) Run the demo

Recommended (full pipeline: data -> signals -> agent -> backtest -> report):
```bash
python run_demo.py --mode agent --ticker MSFT --years 10 --rebalance weekly --outdir outputs --prefix msft
```

Backtest only (no LLM decision step):
```bash
python run_demo.py --mode agent --ticker MSFT --years 10 --rebalance weekly --outdir outputs --prefix msft
```

[Back to top](#top)

---

## Configuration

Configuration is loaded from environment variables (see settings.py).

Required:
- OPENAI_API_KEY

Optional:
- OPENAI_MODEL (default: gpt-4.1-mini)
- OPENAI_MODEL_STRONG (default: gpt-4.1)
- OPENAI_TEMPERATURE (default: 0.2)
- OPENAI_TIMEOUT_S (default: 60)
- LOG_LEVEL (default: INFO)

[Back to top](#top)

---

## Usage

Common flags:
- --mode: agent | backtest | llm
- --ticker: e.g., MSFT
- --years: historical window length
- --rebalance: weekly (default)
- --outdir: output directory (default: outputs)
- --prefix: output filename prefix (default: msft)

If you need a single entrypoint for grading/demo, use run_demo.py.

[Back to top](#top)

---

## Outputs and reproducibility

By default, results are written to the folder specified by --outdir (default: outputs/).
If the folder does not exist, the pipeline will create it automatically.

Typical artifacts:
- {prefix}_report.pdf
- {prefix}_report.md
- {prefix}_metrics.csv
- {prefix}_run_manifest.json
- {prefix}_run_summary.json
- {prefix}_agent_decision.json
- optional: charts/images used in the report

Reproducibility notes:
- Data source: yfinance daily OHLCV
- Indicator computation uses Close/Adj Close depending on implementation
- Decisions computed on day t, applied on day t+1 (1-day lag) if enabled
- Transaction cost model is simplified (fixed cost rate per turnover)

[Back to top](#top)

---

## Repository structure

A minimal map of the codebase:

- run_demo.py
  - Project entrypoint (recommended for grading/demo)
- agent.py
  - Generic agent loop and prompt/schema wiring
- llm_client.py
  - OpenAI client wrapper (json output + retries)
- tools_market_data.py
  - Data download and basic preprocessing
- tools_backtest.py
  - Backtest logic, portfolio accounting, performance metrics
- agent_trader.py
  - Trading-agent specific glue code (signals -> decision -> backtest)
- report_writer.py
  - Markdown + PDF report generation (reportlab)
- settings.py
  - Environment variable loading and validation
- requirements.txt
  - Minimal runnable dependency set
- starter.ipynb
  - Optional notebook for interactive runs
- outputs/
  - Generated artifacts (should not be committed)

[Back to top](#top)

---

## Notes and limitations

- This is a single-asset backtest (MSFT example). Multi-asset support is not implemented.
- Slippage and market impact are not modeled.
- Backtests are not investment advice and may not generalize out-of-sample.
- LLM decisions are stochastic and can vary across runs unless you enforce determinism.

[Back to top](#top)

---

## Troubleshooting

1) git command not found (Windows)
- Install Git for Windows and restart the terminal

2) API key not found
- Ensure .env or API.env exists in project root
- Ensure OPENAI_API_KEY is present and correct

3) PDF generation fails
- Ensure reportlab is installed
- Ensure output directory is writable

4) yfinance download issues
- Check network access
- Retry later (Yahoo rate limits can happen)

[Back to top](#top)

---
