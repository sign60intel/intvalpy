"""Generate and check the formal theorem manifest.

The manifest binds declared machine-checked theorem claims to pinned toolchain
files and proof-file digests. It is deliberately stdlib-only: the Python proof
contract must not depend on the proof assistant installation.

Usage::

    python proofs/manage_theorem_manifest.py --generate
    python proofs/manage_theorem_manifest.py --check
"""

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent
MANIFEST_VERSION = "1.0.0"
TOOLCHAIN_FILES = (
    "lean-toolchain",
    "lakefile.toml",
    "lake-manifest.json",
    "toolchain.json",
)
REGISTRY_NAME = "theorem_registry.json"
MANIFEST_NAME = "theorem_manifest.json"
KERNEL_DIRECTORY = "kernel"
# D6 (2026-12-01): explicit scoped governance transition. The token is a
# governance status only; it does not change any theorem, proof digest,
# toolchain pin, allowed claim, non-claim or verified-ID state. See
# proofs/D6_SCOPED_ONLY_RECORD.md.
GOVERNANCE_STATUS = "scoped_only"


def canonical_json_bytes(value: Any) -> bytes:
    """Return deterministic UTF-8 bytes for hashing or comparison."""
    text = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )
    return text.encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    """Return a lowercase SHA-256 digest."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    """Hash a file without loading the whole file into memory."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> Any:
    """Read a JSON document with a deterministic parse error."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}") from exc


def _require_keys(value: Any, keys: List[str], label: str) -> None:
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    missing = [key for key in keys if key not in value]
    if missing:
        raise ValueError(f"{label} missing keys: {', '.join(missing)}")


def _relative_proof_path(root: Path, value: Any) -> Path:
    if not isinstance(value, str) or not value:
        raise ValueError("theorem proof_file must be a nonempty string")
    candidate = Path(value)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ValueError(f"theorem proof_file must stay inside proofs/: {value}")
    if candidate.parts[0] != KERNEL_DIRECTORY:
        raise ValueError(f"theorem proof_file must live under kernel/: {value}")
    path = root / candidate
    if not path.is_file():
        raise ValueError(f"theorem proof_file does not exist: {value}")
    return path


def _validate_theorem(
    theorem: Any, root: Path, allowed_axioms: set, allowed_claims: set
) -> Dict[str, Any]:
    required = (
        "theorem_id",
        "bound_claim",
        "formal_statement",
        "proof_file",
        "trusted_axioms",
        "external_hypotheses",
        "excluded_claims",
    )
    _require_keys(theorem, list(required), "theorem")

    theorem_id = theorem["theorem_id"]
    bound_claim = theorem["bound_claim"]
    if not isinstance(theorem_id, str) or not theorem_id:
        raise ValueError("theorem_id must be a nonempty string")
    if "verified" in theorem_id.lower():
        raise ValueError(f"theorem_id must not contain 'verified': {theorem_id}")
    if not isinstance(bound_claim, str) or not bound_claim:
        raise ValueError("bound_claim must be a nonempty string")
    if "verified" in bound_claim.lower():
        raise ValueError(f"bound_claim must not contain 'verified': {bound_claim}")
    if bound_claim not in allowed_claims:
        raise ValueError(f"bound_claim is not registered: {bound_claim}")

    statement = theorem["formal_statement"]
    if not isinstance(statement, str) or not statement:
        raise ValueError("formal_statement must be a nonempty string")

    proof_path = _relative_proof_path(root, theorem["proof_file"])

    axioms = theorem["trusted_axioms"]
    if not isinstance(axioms, list) or not all(
        isinstance(item, str) for item in axioms
    ):
        raise ValueError("trusted_axioms must be a list of strings")
    unknown_axioms = sorted(set(axioms) - allowed_axioms)
    if unknown_axioms:
        raise ValueError(
            "trusted_axioms contain non-standard entries: "
            + ", ".join(unknown_axioms)
        )

    hypotheses = theorem["external_hypotheses"]
    if hypotheses != []:
        raise ValueError("machine-checked theorems cannot have external hypotheses")

    excluded = theorem["excluded_claims"]
    if not isinstance(excluded, list) or not excluded or not all(
        isinstance(item, str) and item for item in excluded
    ):
        raise ValueError("excluded_claims must be a nonempty list of strings")

    result = dict(theorem)
    result["proof_file"] = theorem["proof_file"]
    result["_proof_path"] = str(proof_path)
    return result


def load_registry(root: Path = ROOT) -> Dict[str, Any]:
    """Load and validate the theorem declaration registry."""
    registry = load_json(root / REGISTRY_NAME)
    _require_keys(registry, ["manifest_version", "stage", "theorems"], "registry")
    if registry["manifest_version"] != MANIFEST_VERSION:
        raise ValueError(f"unsupported manifest_version: {registry['manifest_version']}")
    if not isinstance(registry["stage"], str) or not registry["stage"]:
        raise ValueError("registry stage must be a nonempty string")
    if not isinstance(registry["theorems"], list):
        raise ValueError("registry theorems must be a list")
    return registry


def toolchain_fingerprint(root: Path) -> Dict[str, str]:
    """Return pinned toolchain metadata and its aggregate digest."""
    parts = []
    for name in TOOLCHAIN_FILES:
        path = root / name
        if not path.is_file():
            raise ValueError(f"missing pinned toolchain file: {name}")
        parts.append(
            canonical_json_bytes({"file": name, "content": path.read_text(encoding="utf-8")})
        )
    return {
        "sha256": sha256_bytes(b"".join(parts)),
        "files": {name: sha256_file(root / name) for name in TOOLCHAIN_FILES},
    }


def build_manifest(root: Path = ROOT) -> Dict[str, Any]:
    """Build the expected manifest from the registry and pinned proof files."""
    registry = load_registry(root)
    toolchain_config = load_json(root / "toolchain.json")
    _require_keys(
        toolchain_config,
        [
            "name",
            "version",
            "release_commit",
            "mathlib_rev",
            "allowed_bound_claims",
            "allowed_standard_axioms",
        ],
        "toolchain.json",
    )
    for field in ("allowed_standard_axioms", "allowed_bound_claims"):
        values = toolchain_config[field]
        if not isinstance(values, list) or not all(
            isinstance(item, str) and item for item in values
        ):
            raise ValueError(f"toolchain.json {field} must be a list of strings")
    allowed_axioms = set(toolchain_config["allowed_standard_axioms"])
    allowed_claims = set(toolchain_config["allowed_bound_claims"])

    proof_files = {}
    kernel_root = root / KERNEL_DIRECTORY
    if kernel_root.is_dir():
        for path in sorted(kernel_root.rglob("*.lean")):
            proof_files[path.relative_to(root).as_posix()] = sha256_file(path)

    seen_ids = set()
    theorems = []
    for theorem in registry["theorems"]:
        validated = _validate_theorem(
            theorem, root, allowed_axioms, allowed_claims
        )
        theorem_id = validated["theorem_id"]
        if theorem_id in seen_ids:
            raise ValueError(f"duplicate theorem_id: {theorem_id}")
        seen_ids.add(theorem_id)
        proof_key = validated["proof_file"]
        digest = proof_files.get(proof_key)
        if digest is None:
            raise ValueError(f"proof_file is not a tracked Lean file: {proof_key}")
        declared = {
            key: value
            for key, value in validated.items()
            if key != "_proof_path"
        }
        declared["statement_sha256"] = sha256_bytes(
            canonical_json_bytes(declared["formal_statement"])
        )
        declared["proof_sha256"] = digest
        theorems.append(declared)

    status = "skeleton_no_theorems" if not theorems else GOVERNANCE_STATUS
    return {
        "manifest_version": MANIFEST_VERSION,
        "stage": registry["stage"],
        "status": status,
        "toolchain": {
            "name": toolchain_config["name"],
            "version": toolchain_config["version"],
            "release_commit": toolchain_config["release_commit"],
            "mathlib_rev": toolchain_config["mathlib_rev"],
            "fingerprint": toolchain_fingerprint(root),
        },
        "proof_files": proof_files,
        "theorems": sorted(theorems, key=lambda item: item["theorem_id"]),
    }


def render_manifest(manifest: Dict[str, Any]) -> str:
    """Render a stable manifest document."""
    return json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def write_manifest(root: Path = ROOT) -> Path:
    """Write the generated manifest and return its path."""
    path = root / MANIFEST_NAME
    path.write_text(render_manifest(build_manifest(root)), encoding="utf-8")
    return path


def check_manifest(root: Path = ROOT) -> bool:
    """Return True when the stored manifest matches the generated one."""
    path = root / MANIFEST_NAME
    if not path.is_file():
        return False
    return path.read_text(encoding="utf-8") == render_manifest(build_manifest(root))


def main(argv: Any = None) -> int:
    """Generate or verify the theorem manifest."""
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--generate", action="store_true", help="write the manifest")
    group.add_argument("--check", action="store_true", help="verify the manifest")
    parser.add_argument(
        "--root",
        type=Path,
        default=ROOT,
        help="proofs directory (defaults to the directory of this script)",
    )
    arguments = parser.parse_args(argv)
    root = arguments.root.resolve()

    if arguments.check:
        if check_manifest(root):
            print(f"theorem manifest is current: {root / MANIFEST_NAME}")
            return 0
        print(f"theorem manifest is stale or missing: {root / MANIFEST_NAME}")
        return 1

    path = write_manifest(root)
    print(f"wrote theorem manifest: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
