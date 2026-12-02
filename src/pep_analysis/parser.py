"""Parse and clean PEP RFC-2822-style headers at a pinned Git commit."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

PINNED_COMMIT = "11c90dd248b4d144a8ded297c40d14685087730f"
PEPS_REPO_URL = "https://github.com/python/peps.git"

AUTHOR_ALIASES: dict[str, str] = {
    "Guido van Rossum": "Guido van Rossum",
    "guido@python.org": "Guido van Rossum",
    "Barry A. Warsaw": "Barry Warsaw",
    "Fred L. Drake, Jr.": "Fred L. Drake Jr.",
    "Fred L. Drake, Jr": "Fred L. Drake Jr.",
    "A.M. Kuchling": "Andrew Kuchling",
}


@dataclass(frozen=True)
class PepRecord:
    pep: int
    path: str
    title: str
    status: str
    pep_type: str
    authors: tuple[str, ...]
    created: date | None


@dataclass
class CleaningStats:
    total_files_in_tree: int = 0
    non_pep_files_skipped: int = 0
    pep_0_excluded: int = 0
    april_fools_excluded: int = 0
    missing_or_invalid_created: int = 0
    author_strings_cleaned: int = 0
    alias_merges: int = 0


def run_git(repo_dir: Path, *args: str) -> str:
    """Execute a git command inside repo_dir and return stdout."""
    res = subprocess.run(
        ["git", "-C", str(repo_dir), *args],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return res.stdout


def ensure_peps_repo(repo_dir: Path) -> None:
    """Clone python/peps into repo_dir if missing and verify PINNED_COMMIT exists."""
    if not (repo_dir / ".git").exists():
        repo_dir.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["git", "clone", "--quiet", PEPS_REPO_URL, str(repo_dir)],
            check=True,
        )
    run_git(repo_dir, "rev-parse", "--verify", f"{PINNED_COMMIT}^{{commit}}")


def normalize_author(raw: str, stats: CleaningStats) -> str:
    """Strip email addresses and parenthetical notes from an author entry."""
    cleaned = re.sub(r"<[^>]+>", "", raw)
    cleaned = re.sub(r"\([^)]*\)", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" ,")
    if cleaned != raw.strip():
        stats.author_strings_cleaned += 1
    if cleaned in AUTHOR_ALIASES:
        canonical = AUTHOR_ALIASES[cleaned]
        if canonical != cleaned:
            stats.alias_merges += 1
        return canonical
    return cleaned


def parse_authors(raw_author_field: str, stats: CleaningStats) -> tuple[str, ...]:
    """Split multi-author headers while preserving 'Jr.' suffixes."""
    protected = re.sub(r",\s*(Jr\.?|Sr\.?|III|II)\b", r" \1", raw_author_field)
    parts = [p.strip() for p in protected.split(",") if p.strip()]
    normalized = [normalize_author(p, stats) for p in parts]
    return tuple(dict.fromkeys(a for a in normalized if a))


def parse_created_date(raw: str) -> date | None:
    """Parse standard 'DD-Mon-YYYY' PEP Created headers."""
    text = raw.strip()
    for fmt in ("%d-%b-%Y", "%d-%B-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def parse_header_block(content: str) -> dict[str, str]:
    """Extract RFC-2822-style metadata headers from the top of a PEP file."""
    headers: dict[str, str] = {}
    current_key: str | None = None
    for line in content.splitlines():
        if not line.strip():
            if headers:
                break
            continue
        if line.startswith((" ", "\t")) and current_key:
            headers[current_key] += " " + line.strip()
            continue
        match = re.match(r"^([A-Za-z][A-Za-z0-9-]*):\s*(.*)$", line)
        if not match:
            break
        current_key = match.group(1).lower()
        headers[current_key] = match.group(2).strip()
    return headers


def load_peps_at_pinned_commit(repo_dir: Path) -> tuple[list[PepRecord], CleaningStats]:
    """Read all PEP proposals strictly at PINNED_COMMIT via git ls-tree and git show."""
    ensure_peps_repo(repo_dir)
    stats = CleaningStats()
    tree_output = run_git(repo_dir, "ls-tree", "-r", "--name-only", PINNED_COMMIT, "peps/")
    paths = [p for p in tree_output.splitlines() if p]
    stats.total_files_in_tree = len(paths)

    records: list[PepRecord] = []
    for path in sorted(paths):
        match = re.match(r"^peps/pep-(\d{4})\.(rst|txt)$", path)
        if not match:
            stats.non_pep_files_skipped += 1
            continue
        pep_num = int(match.group(1))
        if pep_num == 0:
            stats.pep_0_excluded += 1
            continue

        raw_text = run_git(repo_dir, "show", f"{PINNED_COMMIT}:{path}")
        headers = parse_header_block(raw_text)
        status = headers.get("status", "Unknown").strip()
        if status == "April Fool!":
            stats.april_fools_excluded += 1
            continue

        created = parse_created_date(headers.get("created", ""))
        if created is None:
            stats.missing_or_invalid_created += 1

        authors = parse_authors(headers.get("author", ""), stats)
        records.append(
            PepRecord(
                pep=pep_num,
                path=path,
                title=headers.get("title", "").strip(),
                status=status,
                pep_type=headers.get("type", "Unknown").strip(),
                authors=authors,
                created=created,
            )
        )
    return records, stats
