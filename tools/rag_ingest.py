#!/usr/bin/env python3
"""Build or refresh the local ChromaDB knowledge base.

Examples
--------
Index the default source/document set::

    python tools/rag_ingest.py

Re-index everything from scratch::

    python tools/rag_ingest.py --reset

Index only selected paths::

    python tools/rag_ingest.py intvalpy/interval.py proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rag_store import DEFAULT_COLLECTION, DEFAULT_DB_PATH, ingest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "paths",
        nargs="*",
        help="Files or directories to index (default: project source and docs)",
    )
    parser.add_argument(
        "--collection",
        default=DEFAULT_COLLECTION,
        help=f"Chroma collection name (default: {DEFAULT_COLLECTION})",
    )
    parser.add_argument(
        "--db-path",
        default=str(DEFAULT_DB_PATH),
        help=f"Chroma persistence directory (default: {DEFAULT_DB_PATH})",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Delete the collection before indexing",
    )
    args = parser.parse_args()

    summary = ingest(
        [Path(path) for path in args.paths] if args.paths else None,
        collection=args.collection,
        reset=args.reset,
        db_path=Path(args.db_path),
        progress=lambda message: print(message, file=sys.stderr),
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
