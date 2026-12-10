#!/usr/bin/env python3
"""MCP server exposing the local IntvalPy ChromaDB knowledge base.

Run manually for debugging::

    python tools/rag_mcp_server.py

OpenCode starts it over stdio using the ``knowledge`` entry in
``opencode.json``. Tools are grouped under ``tools.knowledge`` in Code Mode.
"""

from __future__ import annotations

import sys
from pathlib import Path

from mcp.server.mcpserver import MCPServer

from rag_store import ingest, search, status

mcp = MCPServer(
    name="knowledge",
    version="0.1.0",
    instructions=(
        "Local retrieval over the IntvalPy repository, its proof/docs, and "
        "the in-repo Shary monograph under book/. Retrieved text is context "
        "only, never a proof: do not treat it as machine-checked evidence or "
        "change claim status based on it."
    ),
)


@mcp.tool()
def search_knowledge_base(
    query: str,
    k: int = 6,
    collection: str | None = None,
) -> dict:
    """Search the local knowledge base for code, theorems, and documents.

    Args:
        query: Natural-language or keyword query.
        k: Maximum number of chunks to return (default 6).
        collection: Optional Chroma collection name (default from config).
    """
    return search(query, k=k, collection=collection)


@mcp.tool()
def knowledge_base_status() -> dict:
    """Report the Chroma persistence path and per-collection chunk counts."""
    return status()


@mcp.tool()
def index_knowledge_base(
    paths: list[str] | None = None,
    reset: bool = False,
    collection: str | None = None,
) -> dict:
    """Index files or directories into the knowledge base.

    Prefer ``python tools/rag_ingest.py`` for large re-indexing. This tool is
    convenient for small incremental updates from an agent session.

    Args:
        paths: Files/directories relative to the repository root. Defaults to
            the project source and documentation set.
        reset: Delete the collection before indexing.
        collection: Optional Chroma collection name.
    """
    selected = [Path(path) for path in paths] if paths else None
    return ingest(
        selected,
        collection=collection,
        reset=reset,
        progress=lambda message: print(message, file=sys.stderr),
    )


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
