#!/usr/bin/env bash
# Build the Stage 5 reference kernel shared library with the pinned Lean runtime.
# Usage: proofs/build_stage5_reference.sh [output.so]
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
BUILD_DIR="$SCRIPT_DIR/.lake/build/stage5"
OUTPUT=${1:-"$BUILD_DIR/libstage5_reference.so"}
mkdir -p "$BUILD_DIR" "$(dirname "$OUTPUT")"

cd "$SCRIPT_DIR"
LEAN_PREFIX=$(lake env lean --print-prefix)
LEAN_C="$BUILD_DIR/Stage5Reference.c"
lake env lean -c "$LEAN_C" kernel/Stage5Reference.lean

# libleanshared.so supplies the cold-path runtime helpers (for example
# lean_uint64_once_cold) that are not present as PIC code in the static
# archives. No handwritten runtime stub is needed.
cc -shared -fPIC -I"$LEAN_PREFIX/include" -o "$OUTPUT" "$LEAN_C" \
  -L"$LEAN_PREFIX/lib/lean" -Wl,-rpath,"$LEAN_PREFIX/lib/lean" \
  -lLean -lLeanc -l:libleanshared.so -lm -ldl -lpthread

echo "$OUTPUT"
