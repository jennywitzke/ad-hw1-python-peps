# Python PEP Governance Analysis

An empirical, reproducible analysis of how the Python language community proposes, debates, and decides changes through **Python Enhancement Proposals (PEPs)** (`python/peps`).

## Key Findings

- **Dataset & Snapshot:** Analysed **747** valid PEPs (out of 825 files in `peps/`, excluding 77 non-PEP assets and 1 April Fools' PEP) at pinned `python/peps` commit **`11c90dd248b4d144a8ded297c40d14685087730f`**.
- **Outcomes:** Of **657** decided proposals, **426** (`64.8%`) reached positive/living states (`375 Final`, `38 Active`, `12 Accepted`, `1 Provisional`) and **206** (`31.4%`) ended in a "no" (`131 Rejected` by decision-makers vs. `75 Withdrawn` by authors).
- **Decision Speed:** Accepted/Final PEPs reach pronouncement in a median of **106.5 days**, compared to **233.0 days** for Rejected PEPs and **609.0 days** for Withdrawn PEPs.
- **Participation & Governance Shift:** Across **372** unique authors, the top 10 authors account for **26.5%** of all PEP credits, while **149** first-time authors joined in the Steering Council era (`2019-2026`). Following the transition from BDFL to the elected Steering Council (PEP 8016), median decision time decreased from **178.0 days** to **124.0 days**.

See the full four-part analysis in [`docs/report.md`](docs/report.md).

## Pinned Snapshot

- **Studied repository:** `[https://github.com/python/peps](https://github.com/python/peps)`
- **Pinned commit hash:** `11c90dd248b4d144a8ded297c40d14685087730f`

## Toolchain

Tested on **Debian 12 (bookworm)** (`python:3.12-slim` container) with:
- **Python:** `3.12.13` (standard library only for analysis execution)
- **Git:** `2.39.5`
- **Ruff:** `0.11.2` (pinned in `requirements-dev.txt` and `pyproject.toml`)

## How to Run from a Fresh Clone

All commands run from the repository root as an unprivileged user and write only inside `data/` (ignored by `.gitignore`):

```bash
git clone [https://github.com/jennywitzke/ad-hw1-python-peps.git](https://github.com/jennywitzke/ad-hw1-python-peps.git)
cd ad-hw1-python-peps

# 1. Clone python/peps into data/peps (if not already present) and run the analysis
PYTHONPATH=src python3 -m pep_analysis.analyze

# 2. Install pinned dev tools and run formatter & linter checks
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

## Repository Structure

```text
├── README.md                  # Project overview, findings summary, toolchain & run instructions
├── LICENSE                    # MIT License
├── pyproject.toml             # Project metadata and Ruff linter/formatter configuration
├── requirements-dev.txt       # Pinned development dependencies (ruff==0.11.2)
├── .gitattributes             # Enforces LF line endings across platforms
├── .editorconfig              # Formatting and indentation rules
├── .gitignore                 # Excludes local data/peps clone, .venv, and caches
├── src/pep_analysis/
│   ├── __init__.py
│   ├── parser.py              # Reads & cleans PEP headers strictly at pinned commit
│   └── analyze.py             # Computes all Part 2 metrics and spot-checks
└── docs/
    ├── report.md              # Full analysis (Parts 1 to 4)
    ├── worklog.md             # Chronological log of steps, decisions, and bug fixes
    └── links.md               # All external references with access dates
```
