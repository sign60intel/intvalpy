#!/usr/bin/env python3
"""Measure and check theorem-level coverage of Shary's monograph.

The curated list lives in ``BOOK_THEOREM_INDEX.md`` as a fenced JSON block.
This tool cross-checks every declared status against the actual proof code:

* ``M`` — the claim is a Lean theorem in ``proofs/theorem_manifest.json``;
* ``C`` — the claim is registered in ``intvalpy/kernel/proof_carrying.py``
  but has no Lean theorem;
* ``W`` — no claim, only an implementation/tests;
* ``A`` — no implementation and no claim.

Examples
--------
Check the index against the code::

    python tools/book_coverage.py --check

Print the per-chapter table and the Book Coverage Index::

    python tools/book_coverage.py

Emit machine-readable JSON::

    python tools/book_coverage.py --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX_PATH = ROOT / "BOOK_THEOREM_INDEX.md"
MANIFEST_PATH = ROOT / "proofs" / "theorem_manifest.json"
PROOF_CARRYING_PATH = ROOT / "intvalpy" / "kernel" / "proof_carrying.py"

WEIGHTS = {
    ("M", "full"): 1.0,
    ("M", "partial"): 0.5,
    ("C", "partial"): 0.5,
    ("W", "none"): 0.1,
    ("A", "none"): 0.0,
}

STATUSES = {"M", "C", "W", "A"}
SCOPES = {"full", "partial", "none"}


class CoverageError(Exception):
    """Raised when the index is inconsistent with the code."""


def load_index(path: Path = INDEX_PATH) -> dict:
    text = path.read_text(encoding="utf-8")
    match = re.search(r"```json\s*(.*?)```", text, re.S)
    if not match:
        raise CoverageError(f"no ```json block in {path}")
    try:
        data = json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        raise CoverageError(f"invalid JSON in {path}: {exc}") from exc
    if not isinstance(data.get("theorems"), list):
        raise CoverageError("index JSON must contain a 'theorems' list")
    return data


def load_manifest_claims(path: Path = MANIFEST_PATH) -> set[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {item["bound_claim"] for item in data["theorems"]}


def load_registry_claims(path: Path = PROOF_CARRYING_PATH) -> set[str]:
    source = path.read_text(encoding="utf-8")
    return set(
        re.findall(r"'([a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+\.v\d+)'", source)
    )


def expected_status(claim: str | None, lean: set[str], registry: set[str]) -> str:
    if not claim:
        return "W"
    if claim in lean:
        return "M"
    if claim in registry:
        return "C"
    return "?"


def weight(entry: dict) -> float:
    return WEIGHTS[(entry["status"], entry["scope"])]


def validate(index: dict, lean: set[str], registry: set[str]) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    for entry in index["theorems"]:
        ident = entry.get("id")
        label = f"{ident}"
        if not ident:
            errors.append("entry without id")
            continue
        if ident in seen:
            errors.append(f"{label}: duplicate id")
        seen.add(ident)
        status = entry.get("status")
        scope = entry.get("scope")
        claim = entry.get("claim")
        if status not in STATUSES:
            errors.append(f"{label}: bad status {status!r}")
            continue
        if scope not in SCOPES:
            errors.append(f"{label}: bad scope {scope!r}")
            continue
        if (status, scope) not in WEIGHTS:
            errors.append(f"{label}: unsupported status/scope {status}/{scope}")
        chapter = entry.get("chapter")
        if not isinstance(chapter, int) or not 1 <= chapter <= 12:
            errors.append(f"{label}: bad chapter {chapter!r}")
        if status in {"W", "A"} and claim:
            errors.append(f"{label}: {status} must not carry a claim")
            continue
        if status in {"M", "C"} and not claim:
            errors.append(f"{label}: {status} requires a claim")
            continue
        if not claim:
            continue
        actual = expected_status(claim, lean, registry)
        if actual == "?":
            errors.append(f"{label}: claim {claim} is not registered")
            continue
        if actual != status:
            errors.append(
                f"{label}: declared {status}, but {claim} is {actual} in code"
            )
    return errors


def summarize(index: dict) -> dict:
    themes = index["theorems"]
    total_weight = sum(weight(entry) for entry in themes)
    total = len(themes)
    per_chapter: dict[int, dict] = defaultdict(
        lambda: {"n": 0, "weight": 0.0, "statuses": Counter()}
    )
    for entry in themes:
        bucket = per_chapter[entry["chapter"]]
        bucket["n"] += 1
        bucket["weight"] += weight(entry)
        bucket["statuses"][entry["status"]] += 1
    return {
        "n": total,
        "weight": round(total_weight, 4),
        "bci": round(total_weight / total, 4) if total else 0.0,
        "statuses": dict(Counter(entry["status"] for entry in themes)),
        "per_chapter": {
            chapter: {
                "n": data["n"],
                "weight": round(data["weight"], 4),
                "bci": round(data["weight"] / data["n"], 4) if data["n"] else 0.0,
                "statuses": dict(data["statuses"]),
            }
            for chapter, data in sorted(per_chapter.items())
        },
    }


def print_table(summary: dict) -> None:
    print(f"theorems: {summary['n']}")
    print(f"weight:   {summary['weight']}")
    print(f"BCI:      {summary['bci']}")
    print(f"statuses: {summary['statuses']}")
    print()
    print("chapter  n  weight  BCI    statuses")
    for chapter, data in summary["per_chapter"].items():
        statuses = ", ".join(
            f"{key}:{value}" for key, value in sorted(data["statuses"].items())
        )
        print(
            f"{chapter:>7}  {data['n']:>1}  {data['weight']:>6}  "
            f"{data['bci']:>5}  {statuses}"
        )
    missing = [chapter for chapter in range(1, 13) if chapter not in summary["per_chapter"]]
    if missing:
        print(f"\nchapters without index entries: {missing}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit non-zero if the index disagrees with the proof code",
    )
    parser.add_argument("--json", action="store_true", help="print JSON summary")
    parser.add_argument(
        "--index",
        default=str(INDEX_PATH),
        help="path to BOOK_THEOREM_INDEX.md",
    )
    args = parser.parse_args(argv)

    try:
        index = load_index(Path(args.index))
        lean = load_manifest_claims()
        registry = load_registry_claims()
        errors = validate(index, lean, registry)
    except (CoverageError, OSError, KeyError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    summary = summarize(index)
    if errors:
        print("book coverage index is inconsistent:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print_table(summary)
        if args.check:
            print("\nindex is consistent with the proof code")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
