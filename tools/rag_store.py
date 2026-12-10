"""Local ChromaDB knowledge base shared by the RAG CLI and MCP server.

The index is intentionally simple and offline-friendly:

* source files are split into overlapping line/paragraph chunks;
* each chunk carries its repository-relative path and line range;
* embeddings use ChromaDB's built-in local model (ONNX MiniLM).

Nothing here is a proof or a trusted artifact: retrieved text is only context
for the agent.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Callable, Iterable, Iterator

import chromadb

REPO_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_COLLECTION = os.environ.get("RAG_COLLECTION", "intvalpy")
DEFAULT_DB_PATH = Path(
    os.environ.get("RAG_DB_PATH", str(REPO_ROOT / ".rag" / "chroma"))
)

MAX_CHUNK_CHARS = 1600
CODE_OVERLAP_LINES = 8
MAX_FILE_BYTES = 8 * 1024 * 1024  # the in-repo monograph is ~2.4 MB of text
ADD_BATCH_SIZE = 128

CODE_EXTS = {
    ".py",
    ".lean",
    ".c",
    ".h",
    ".cc",
    ".cpp",
    ".hpp",
    ".rs",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".go",
    ".rb",
    ".sh",
    ".bash",
    ".toml",
    ".json",
    ".jsonc",
    ".yml",
    ".yaml",
    ".ini",
    ".cfg",
    ".cmake",
}

DOC_EXTS = {".md", ".markdown", ".rst", ".txt", ".tex", ".org"}

IGNORE_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".rag",
    ".lake",
    ".lake-cache",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
    "site-packages",
    ".tox",
    ".eggs",
    "intvalpy.egg-info",
    ".idea",
    ".vs",
}

DEFAULT_PATHS = [
    REPO_ROOT / "intvalpy",
    REPO_ROOT / "test",
    REPO_ROOT / "doc",
    REPO_ROOT / "proofs",
    REPO_ROOT / "book",
    REPO_ROOT / "AGENTS.md",
    REPO_ROOT / "README.md",
    REPO_ROOT / "LEVEL3_PLAN.md",
    REPO_ROOT / "LEVEL4_PLAN.md",
    REPO_ROOT / "tools",
]


def _is_ignored(path: Path) -> bool:
    return any(part in IGNORE_DIRS for part in path.parts)


def _iter_files(paths: Iterable[Path]) -> Iterator[Path]:
    for raw in paths:
        path = raw if raw.is_absolute() else (REPO_ROOT / raw)
        path = path.resolve()
        if path.is_file():
            if not _is_ignored(path.relative_to(REPO_ROOT)):
                yield path
            continue
        if path.is_dir():
            for candidate in sorted(path.rglob("*")):
                if not candidate.is_file():
                    continue
                try:
                    relative = candidate.relative_to(REPO_ROOT)
                except ValueError:
                    relative = candidate
                if _is_ignored(relative):
                    continue
                yield candidate


def _is_text_file(path: Path) -> bool:
    suffix = path.suffix.lower()
    if suffix in CODE_EXTS or suffix in DOC_EXTS:
        return True
    if suffix:
        return False
    # Extensionless text files such as LICENSE.
    return path.name.upper() in {"LICENSE", "NOTICE", "AUTHORS", "CHANGELOG"}


def _read_text(path: Path) -> str | None:
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _chunk_code(text: str) -> list[tuple[int, int, str]]:
    lines = text.splitlines()
    total = len(lines)
    chunks: list[tuple[int, int, str]] = []
    start = 0
    while start < total:
        end = start
        size = 0
        while end < total:
            line_size = len(lines[end]) + 1
            if end > start and size + line_size > MAX_CHUNK_CHARS:
                break
            size += line_size
            end += 1
        block = "\n".join(lines[start:end])
        if block.strip():
            chunks.append((start + 1, end, block))
        if end >= total:
            break
        start = max(start + 1, end - CODE_OVERLAP_LINES)
    return chunks


def _chunk_doc(text: str) -> list[tuple[int, int, str]]:
    lines = text.splitlines()
    blocks: list[tuple[int, int, str]] = []
    start: int | None = None
    buffer: list[str] = []
    for number, line in enumerate(lines, 1):
        if line.strip():
            if start is None:
                start = number
            buffer.append(line)
        elif buffer and start is not None:
            blocks.append((start, number - 1, "\n".join(buffer)))
            start = None
            buffer = []
    if buffer and start is not None:
        blocks.append((start, len(lines), "\n".join(buffer)))

    chunks: list[tuple[int, int, str]] = []
    current: list[str] = []
    current_start: int | None = None
    current_end: int | None = None
    size = 0
    for block_start, block_end, block_text in blocks:
        if len(block_text) > MAX_CHUNK_CHARS:
            if current and current_start is not None and current_end is not None:
                chunks.append((current_start, current_end, "\n\n".join(current)))
            current, size, current_start, current_end = [], 0, None, None
            chunks.extend(_chunk_code(block_text))
            continue
        addition = len(block_text) + 2
        if current and size + addition > MAX_CHUNK_CHARS:
            assert current_start is not None and current_end is not None
            chunks.append((current_start, current_end, "\n\n".join(current)))
            current, size, current_start, current_end = [], 0, None, None
        if not current:
            current_start = block_start
        current.append(block_text)
        current_end = block_end
        size += addition
    if current and current_start is not None and current_end is not None:
        chunks.append((current_start, current_end, "\n\n".join(current)))
    return chunks


def chunk_file(path: Path) -> list[tuple[int, int, str, str]]:
    """Return (start_line, end_line, chunk, kind) for one file."""
    text = _read_text(path)
    if text is None or not text.strip():
        return []
    try:
        relative = str(path.resolve().relative_to(REPO_ROOT))
    except ValueError:
        relative = str(path)
    suffix = path.suffix.lower()
    if suffix in CODE_EXTS:
        return [(s, e, t, "code") for s, e, t in _chunk_code(text)]
    if suffix in DOC_EXTS:
        return [(s, e, t, "doc") for s, e, t in _chunk_doc(text)]
    return [(s, e, t, "text") for s, e, t in _chunk_doc(text)]


def get_client(path: Path | None = None) -> chromadb.ClientAPI:
    db_path = Path(path) if path is not None else DEFAULT_DB_PATH
    db_path.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(db_path))


def get_fresh_client(path: Path | None = None) -> chromadb.ClientAPI:
    """Return a client whose segments are reloaded from disk.

    Chroma keeps one shared system per process and caches the loaded HNSW
    segments. Writes made by another process (for example a CLI ingest run
    while the MCP server is up) are invisible to that cache. Dropping the
    cache before opening the client makes ``search`` see the current index.
    """
    client = get_client(path)
    try:
        client.clear_system_cache()
    except Exception:
        return client
    return get_client(path)


def get_collection(
    client: chromadb.ClientAPI, name: str | None = None
) -> chromadb.Collection:
    return client.get_or_create_collection(
        name=name or DEFAULT_COLLECTION,
        metadata={"hnsw:space": "cosine"},
    )


def _document_id(source: str, start: int, end: int, text: str) -> str:
    digest = hashlib.sha1(
        f"{source}:{start}:{end}:{text}".encode("utf-8")
    ).hexdigest()
    return digest


def ingest(
    paths: Iterable[Path] | None = None,
    *,
    collection: str | None = None,
    reset: bool = False,
    db_path: Path | None = None,
    progress: Callable[[str], None] | None = None,
) -> dict:
    """Index ``paths`` into the Chroma collection and return a summary."""
    selected = list(paths) if paths else list(DEFAULT_PATHS)
    client = get_client(db_path)
    name = collection or DEFAULT_COLLECTION

    if reset:
        try:
            client.delete_collection(name)
        except Exception:
            pass
    target = get_collection(client, name)

    ids: list[str] = []
    documents: list[str] = []
    metadatas: list[dict] = []
    files_seen = 0
    chunks_seen = 0
    skipped = 0

    for path in _iter_files(selected):
        if not _is_text_file(path):
            skipped += 1
            continue
        try:
            relative = str(path.resolve().relative_to(REPO_ROOT))
        except ValueError:
            relative = str(path)
        pieces = chunk_file(path)
        if not pieces:
            skipped += 1
            continue
        files_seen += 1
        for start, end, text, kind in pieces:
            ids.append(_document_id(relative, start, end, text))
            documents.append(text)
            metadatas.append(
                {
                    "source": relative,
                    "start_line": start,
                    "end_line": end,
                    "kind": kind,
                    "ext": path.suffix.lower(),
                }
            )
            chunks_seen += 1
            if len(ids) >= ADD_BATCH_SIZE:
                target.add(ids=ids, documents=documents, metadatas=metadatas)
                ids, documents, metadatas = [], [], []
                if progress:
                    progress(f"indexed {chunks_seen} chunks")
    if ids:
        target.add(ids=ids, documents=documents, metadatas=metadatas)

    return {
        "collection": name,
        "db_path": str((db_path or DEFAULT_DB_PATH).resolve()),
        "files_indexed": files_seen,
        "chunks_indexed": chunks_seen,
        "files_skipped": skipped,
        "total_in_collection": target.count(),
    }


def search(
    query: str,
    *,
    k: int = 6,
    collection: str | None = None,
    db_path: Path | None = None,
) -> dict:
    """Return the nearest chunks for ``query``."""
    if not query.strip():
        return {"query": query, "results": [], "error": "empty query"}
    client = get_fresh_client(db_path)
    name = collection or DEFAULT_COLLECTION
    target = get_collection(client, name)
    if target.count() == 0:
        return {
            "query": query,
            "collection": name,
            "results": [],
            "error": "collection is empty; run tools/rag_ingest.py first",
        }
    count = max(1, int(k))
    raw = target.query(
        query_texts=[query],
        n_results=count,
        include=["documents", "metadatas", "distances"],
    )
    results = []
    documents = raw.get("documents", [[]])[0]
    metadatas = raw.get("metadatas", [[]])[0]
    distances = raw.get("distances", [[]])[0]
    for text, meta, distance in zip(documents, metadatas, distances):
        meta = meta or {}
        results.append(
            {
                "source": meta.get("source"),
                "start_line": meta.get("start_line"),
                "end_line": meta.get("end_line"),
                "kind": meta.get("kind"),
                "score": round(1.0 - float(distance), 4),
                "text": text,
            }
        )
    return {"query": query, "collection": name, "results": results}


def status(db_path: Path | None = None) -> dict:
    client = get_client(db_path)
    collections = []
    for item in client.list_collections():
        name = item if isinstance(item, str) else getattr(item, "name", str(item))
        try:
            count = client.get_collection(name).count()
        except Exception:
            count = None
        collections.append({"name": name, "count": count})
    return {
        "db_path": str((db_path or DEFAULT_DB_PATH).resolve()),
        "default_collection": DEFAULT_COLLECTION,
        "collections": collections,
    }
