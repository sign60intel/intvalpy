# Agent instructions — IntvalPy

## Project context

IntvalPy is a Python interval-arithmetic package with a machine-checked Lean
kernel and a scoped proof package under `proofs/`. Treat proof artifacts as
strict evidence: retrieved documentation is context, not proof.

## Local knowledge base (RAG)

A local ChromaDB index is exposed through the `knowledge` MCP server. Use it to
find code, theorems, audits, and documentation without pasting whole files into
the prompt.

### When to use it

Call the knowledge base before answering or editing when the task involves:

- locating a class, function, theorem, audit, or design decision;
- interval arithmetic, binary64/outward rounding, or rational witnesses;
- the proof boundary (`SCOPED_COMPLETION_RECORD.md`, `theorem_manifest.json`,
  audits, non-claims);
- "where is X", "how is Y implemented", "what does the spec say about Z".

Do not use it as a substitute for reading the exact file before a code change.
After retrieving a chunk, open the cited `source` and line range when the edit
depends on details.

### Tools

Under OpenCode Code Mode (default) the server is grouped as `knowledge`:

```js
// Search the index.
const hits = await tools.knowledge.search_knowledge_base({
  query: "outward rounding binary64 sqrt",
  k: 6,
});

// Inspect the index.
const info = await tools.knowledge.knowledge_base_status({});

// Small incremental update from a session.
await tools.knowledge.index_knowledge_base({
  paths: ["proofs/AUDIT70_P2_CI_COVERAGE_REPORT.md"],
});
```

If Code Mode is disabled for this server, the direct names are
`knowledge_search_knowledge_base`, `knowledge_base_status`, and
`knowledge_index_knowledge_base`.

Each result contains `source`, `start_line`, `end_line`, `kind`, `score`, and a
`text` chunk. Prefer higher `score` and verify against the real file.

### Building or refreshing the index

Run the CLI from the repository root:

```bash
# Default source + docs set (intvalpy, test, doc, proofs, AGENTS.md, plans)
python tools/rag_ingest.py

# Rebuild from scratch
python tools/rag_ingest.py --reset

# Index selected paths only
python tools/rag_ingest.py intvalpy/interval.py proofs/WINDOWS_PROOF_DEFERRED.md
```

The index is stored in `.rag/chroma` (gitignored) and uses ChromaDB's built-in
local embedding model, so no API key or cloud service is needed. The MCP entry
in `opencode.json` uses the Python interpreter that has `chromadb` and `mcp`
installed; update that path if the environment moves.

### Boundaries

- Retrieval is not a proof and does not change theorem or manifest status.
- Never mark a claim `verified`, close F-04/C6, or declare a level based on RAG
  output.
- Keep `proofs/theorem_manifest.json` frozen unless a separate, explicit
  decision authorises a change.
- Do not index `.lake`, `.rag`, virtual environments, build output, or secrets.
