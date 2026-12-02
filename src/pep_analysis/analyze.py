"""Compute all Part 2 PEP governance metrics strictly at PINNED_COMMIT."""

from __future__ import annotations

import re
import statistics
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

from pep_analysis.parser import (
    PINNED_COMMIT,
    PepRecord,
    load_peps_at_pinned_commit,
    run_git,
)

TERMINAL_ACCEPTED = {"Final", "Accepted", "Active", "Provisional"}
TERMINAL_REJECTED = {"Rejected"}
TERMINAL_WITHDRAWN = {"Withdrawn"}
TERMINAL_SUPERSEDED = {"Superseded"}
ALL_TERMINAL = TERMINAL_ACCEPTED | TERMINAL_REJECTED | TERMINAL_WITHDRAWN | TERMINAL_SUPERSEDED

BDFL_STEPDOWN_DATE = date(2018, 7, 12)
STEERING_COUNCIL_DATE = date(2019, 2, 4)
SPOT_CHECK_PEPS = (8, 20, 484, 572, 8016)


def extract_decision_dates(repo_dir: Path) -> dict[int, date]:
    """Scan full git history up to PINNED_COMMIT across root-to-peps/ directory moves."""
    log_text = run_git(
        repo_dir,
        "log",
        "--reverse",
        "--format=COMMIT_DATE:%cs",
        "-p",
        "-U0",
        PINNED_COMMIT,
    )
    decision_dates: dict[int, date] = {}
    current_date: date | None = None
    current_pep: int | None = None

    for line in log_text.splitlines():
        if line.startswith("COMMIT_DATE:"):
            current_date = datetime.strptime(line.split(":", 1)[1], "%Y-%m-%d").date()
        elif line.startswith("+++ b/"):
            m_file = re.search(r"(?:^|/)pep-(\d{4})\.(?:rst|txt)$", line[6:])
            current_pep = int(m_file.group(1)) if m_file else None
        elif line.startswith("+") and not line.startswith("+++"):
            m = re.match(r"^\+:?Status:\s*(.+)$", line, re.IGNORECASE)
            if m and current_pep is not None and current_date and current_pep not in decision_dates:
                status_val = m.group(1).strip()
                if status_val in ALL_TERMINAL:
                    decision_dates[current_pep] = current_date
    return decision_dates


def summarize_durations(days_list: list[int]) -> str:
    """Format count, median, mean, min, and max for a list of day durations."""
    if not days_list:
        return "n=0"
    ordered = sorted(days_list)
    med = statistics.median(ordered)
    mean = statistics.mean(ordered)
    return (
        f"n={len(ordered)}, median={med:.1f}d, mean={mean:.1f}d, "
        f"min={ordered[0]}d, max={ordered[-1]}d"
    )


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    peps_dir = repo_root / "data" / "peps"

    records, stats = load_peps_at_pinned_commit(peps_dir)
    decision_dates = extract_decision_dates(peps_dir)

    print(f"=== SNAPSHOT & CLEANING SUMMARY (commit {PINNED_COMMIT}) ===")
    print(f"Total files in peps/ tree:      {stats.total_files_in_tree}")
    print(f"Non-PEP files skipped:          {stats.non_pep_files_skipped}")
    print(f"PEP 0 index excluded:           {stats.pep_0_excluded}")
    print(f"April Fool! PEPs excluded:      {stats.april_fools_excluded}")
    print(f"Valid PEPs analyzed:            {len(records)}")
    print(f"Missing/invalid Created dates:  {stats.missing_or_invalid_created}")
    print(f"Author strings normalized:      {stats.author_strings_cleaned}")
    print(f"Author alias merges:            {stats.alias_merges}\n")

    print("=== 1. OUTCOMES BY STATUS ===")
    status_counts = Counter(r.status for r in records)
    for status, count in status_counts.most_common():
        pct = (count / len(records)) * 100
        print(f"  {status:<15} {count:>4} ({pct:5.1f}%)")
    decided = sum(status_counts[s] for s in ALL_TERMINAL)
    rej_count = status_counts["Rejected"]
    wdr_count = status_counts["Withdrawn"]
    no_count = rej_count + wdr_count
    print(f"Total decided (terminal):       {decided}")
    print(
        f"Rejected vs Withdrawn:          Rejected={rej_count}, Withdrawn={wdr_count} "
        f"(combined 'no' = {no_count}/{decided} = {no_count / decided * 100:.1f}%)\n"
    )

    print("=== 2. TIME TO DECISION (CREATED -> FIRST TERMINAL STATUS COMMIT) ===")
    durations_by_group: dict[str, list[int]] = defaultdict(list)
    negative_durations = 0
    missing_decision_date = 0
    for r in records:
        if r.status not in ALL_TERMINAL:
            continue
        dec_date = decision_dates.get(r.pep)
        if not r.created or not dec_date:
            missing_decision_date += 1
            continue
        delta = (dec_date - r.created).days
        if delta < 0:
            negative_durations += 1
            continue
        if r.status in TERMINAL_ACCEPTED:
            durations_by_group["Accepted/Final/Active/Prov"].append(delta)
        elif r.status in TERMINAL_REJECTED:
            durations_by_group["Rejected"].append(delta)
        elif r.status in TERMINAL_WITHDRAWN:
            durations_by_group["Withdrawn"].append(delta)
        else:
            durations_by_group["Superseded"].append(delta)

    for label, vals in durations_by_group.items():
        print(f"  {label:<28} {summarize_durations(vals)}")
    print(f"Excluded negative-day anomalies (historical import artifacts): {negative_durations}")
    print(
        f"Missing Created or decision commit date:                       {missing_decision_date}\n"
    )

    print("=== 3. PARTICIPATION & AUTHOR CONCENTRATION ===")
    author_pep_counts: Counter[str] = Counter()
    first_year_by_author: dict[str, int] = {}
    for r in sorted(records, key=lambda x: (x.created or date.max, x.pep)):
        for author in r.authors:
            author_pep_counts[author] += 1
            if r.created and author not in first_year_by_author:
                first_year_by_author[author] = r.created.year

    total_slots = sum(author_pep_counts.values())
    unique_authors = len(author_pep_counts)
    one_time = sum(1 for c in author_pep_counts.values() if c == 1)
    top1 = sum(c for _, c in author_pep_counts.most_common(1))
    top5 = sum(c for _, c in author_pep_counts.most_common(5))
    top10 = sum(c for _, c in author_pep_counts.most_common(10))
    print(f"Unique authors:                 {unique_authors}")
    print(f"Total author-PEP credits:       {total_slots}")
    print(f"Single-PEP authors:             {one_time} ({one_time / unique_authors * 100:.1f}%)")
    print(f"Top 1 author share:             {top1}/{total_slots} ({top1 / total_slots * 100:.1f}%)")
    print(f"Top 5 authors share:            {top5}/{total_slots} ({top5 / total_slots * 100:.1f}%)")
    print(
        f"Top 10 authors share:           {top10}/{total_slots} ({top10 / total_slots * 100:.1f}%)"
    )
    print("Top 10 authors:")
    for author, count in author_pep_counts.most_common(10):
        print(f"  {author:<28} {count:>3} PEPs")

    new_authors_by_era: Counter[str] = Counter()
    for yr in first_year_by_author.values():
        if yr <= 2008:
            new_authors_by_era["2000-2008 (Early BDFL)"] += 1
        elif yr <= 2018:
            new_authors_by_era["2009-2018 (Late BDFL / GitHub move)"] += 1
        else:
            new_authors_by_era["2019-2026 (Steering Council)"] += 1
    print("New first-time authors by era:")
    for era, cnt in sorted(new_authors_by_era.items()):
        print(f"  {era:<38} {cnt:>4}")
    print()

    print(
        "=== 4. GOVERNANCE SHIFT: BDFL ERA (< 2018-07-12) VS STEERING COUNCIL (>= 2019-02-04) ==="
    )
    eras: dict[str, list[PepRecord]] = {
        "BDFL Era (before 2018-07-12)": [
            r for r in records if r.created and r.created < BDFL_STEPDOWN_DATE
        ],
        "Interregnum (2018-07-12 to 2019-02-03)": [
            r
            for r in records
            if r.created and BDFL_STEPDOWN_DATE <= r.created < STEERING_COUNCIL_DATE
        ],
        "Steering Council Era (>= 2019-02-04)": [
            r for r in records if r.created and r.created >= STEERING_COUNCIL_DATE
        ],
    }
    for era_name, group in eras.items():
        acc = sum(1 for r in group if r.status in TERMINAL_ACCEPTED)
        rej = sum(1 for r in group if r.status in TERMINAL_REJECTED)
        wdr = sum(1 for r in group if r.status in TERMINAL_WITHDRAWN)
        era_days = [
            (decision_dates[r.pep] - r.created).days
            for r in group
            if r.created
            and r.pep in decision_dates
            and (decision_dates[r.pep] - r.created).days >= 0
        ]
        med_str = f"{statistics.median(era_days):.1f}d" if era_days else "n/a"
        print(
            f"  {era_name:<38} total={len(group):>3}, accepted={acc:>3}, "
            f"rejected={rej:>3}, withdrawn={wdr:>3}, median_decision={med_str}"
        )
    print()

    print("=== 5. SPOT-CHECK SAMPLE PEPS ===")
    by_num = {r.pep: r for r in records}
    for num in SPOT_CHECK_PEPS:
        r = by_num.get(num)
        if r:
            dec = decision_dates.get(r.pep)
            delta = (dec - r.created).days if (r.created and dec) else None
            print(
                f"  PEP {r.pep:<4} | {r.status:<10} | created={r.created} | "
                f"decided={dec} ({delta}d) | authors={', '.join(r.authors)} | {r.title}"
            )


if __name__ == "__main__":
    main()
