# Worklog

## 2026-12-02 — Repository Setup, Parser Implementation, Bug Fix, and Report

1. **Standalone repository setup:** Initialized `ad-hw1-python-peps` separately from the course project with `README.md`, `LICENSE` (MIT), `.gitignore`, `.gitattributes` (`* text=auto eol=lf`), `.editorconfig`, `pyproject.toml`, and `docs/`.
2. **Snapshot pinning:** Cloned `[https://github.com/python/peps](https://github.com/python/peps)` into `data/peps` (excluded via `.gitignore`) and pinned commit `11c90dd248b4d144a8ded297c40d14685087730f` using `git -C data/peps rev-parse HEAD`.
3. **Header parser (`src/pep_analysis/parser.py`):** Implemented extraction using `git ls-tree` and `git show 11c90dd248b4d144a8ded297c40d14685087730f:<path>` so the working tree is never read directly. Verified `747` valid PEPs after skipping `77` non-PEP files and `1` April Fools' PEP (`PEP 401`).
4. **Dead end & bug fix in decision-date extraction:** Initial `git log ... -- peps/` scoped history only to `peps/`. Spot-checking `PEP 8`, `PEP 20`, `PEP 484`, `PEP 572`, and `PEP 8016` revealed all five showing `2023-09-09`—the date PEP files were moved from the repository root into `peps/`. Updated `extract_decision_dates()` in `src/pep_analysis/analyze.py` to scan the full repository history up to `11c90dd248b4d144a8ded297c40d14685087730f` across file renames; re-running (`PYTHONPATH=src python -m pep_analysis.analyze`) confirmed accurate historical dates (`PEP 572` decided `2018-07-11`, `PEP 8016` decided `2018-12-17`).
5. **Report, links, and Linux container verification:** Authored `docs/report.md` (Parts 1–4) and `docs/links.md`, verified Ruff formatting and linting (`ruff check .` and `ruff format --check .`), and tested end-to-end execution in a clean Debian Linux container (`python:3.12-slim`).
