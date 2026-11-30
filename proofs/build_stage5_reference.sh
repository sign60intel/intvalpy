#!/usr/bin/env bash
# Build the Stage 5 reference kernel shared library with the pinned Lean runtime.
# Usage: proofs/build_stage5_reference.sh [output.so]
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
BUILD_DIR="$SCRIPT_DIR/.lake/build/stage5"
OUTPUT=${1:-"$BUILD_DIR/libstage5_reference.so"}
mkdir -p "$BUILD_DIR" "$(dirname "$OUTPUT")"

# WP-5 slice 2 build contract: compiler identity, GNU ld package identity, the
# selected GCC 14 runtime and reassociation-safe flags are pinned. GCC's
# crtbeginS.o contributes a .comment string to the ELF, so a different GCC
# installation changes the byte-exact library hash even when the generated C,
# clang and binutils are identical. Reassociation is
# irrelevant for the integer-only extraction but is forbidden explicitly so a
# future floating-point extension cannot silently change proof-relevant
# behaviour.
PINNED_CC='Ubuntu clang version 22.1.8 (++20260613092327+e80beda6e255-1~exp1~20260613092437.81)'
PINNED_BINUTILS='2.38-4ubuntu2.14'
PINNED_GCC='14.3.0-12ubuntu1~22~ppa2'
PINNED_FLAGS='-shared -fPIC -fno-fast-math -ffp-contract=off -fno-associative-math'
CC_VERSION=$(cc --version | head -n 1)
if [ "$CC_VERSION" != "$PINNED_CC" ]; then
  echo "unsupported cc version: $CC_VERSION" >&2
  exit 1
fi
if ! command -v dpkg-query >/dev/null 2>&1; then
  echo "dpkg-query is required for the pinned binutils check" >&2
  exit 1
fi
BINUTILS_VERSION=$(dpkg-query -W -f='${Version}' binutils)
if [ "$BINUTILS_VERSION" != "$PINNED_BINUTILS" ]; then
  echo "unsupported binutils version: $BINUTILS_VERSION (expected $PINNED_BINUTILS)" >&2
  exit 1
fi
GCC_VERSION=$(dpkg-query -W -f='${Version}' gcc-14)
if [ "$GCC_VERSION" != "$PINNED_GCC" ]; then
  echo "unsupported gcc-14 version: $GCC_VERSION (expected $PINNED_GCC)" >&2
  exit 1
fi
CRTBEGIN=$(cc --print-file-name=crtbeginS.o)
case "$CRTBEGIN" in
  */14/crtbeginS.o) ;;
  *)
    echo "clang selected an unexpected GCC runtime: $CRTBEGIN" >&2
    exit 1
    ;;
esac
case " $PINNED_FLAGS " in
  *-ffast-math*|*-fassociative-math*|*-funsafe-math-optimizations*|*-ffp-contract=fast*|*-Ofast*|*-fno-signed-zeros*|*-fno-trapping-math*)
    echo "pinned flags contain a forbidden reassociation flag" >&2
    exit 1
    ;;
esac

cd "$SCRIPT_DIR"
LEAN_PREFIX=$(lake env lean --print-prefix)
# The exported functions live in a core-only module, so the generated C has
# no Mathlib or OutwardRounding initializer dependency and the library can be
# loaded with ordinary dlopen semantics.
LEAN_C="$BUILD_DIR/Stage5Mirror.c"
lake env lean -c "$LEAN_C" kernel/Stage5Mirror.lean
echo "lean-prefix $LEAN_PREFIX"
for library in libLean.a libLeanc.a libleanshared.so; do
  sha256sum "$LEAN_PREFIX/lib/lean/$library"
done

# libleanshared.so supplies the cold-path runtime helpers (for example
# lean_uint64_once_cold) that are not present as PIC code in the static
# archives. No handwritten runtime stub is needed.
cc $PINNED_FLAGS -I"$LEAN_PREFIX/include" -o "$OUTPUT" "$LEAN_C" \
  -L"$LEAN_PREFIX/lib/lean" -Wl,-rpath,"$LEAN_PREFIX/lib/lean" \
  -lLean -lLeanc -l:libleanshared.so -lm -ldl -lpthread

echo "generated-c-sha256 $(sha256sum "$LEAN_C" | cut -d' ' -f1)"
echo "library-sha256 $(sha256sum "$OUTPUT" | cut -d' ' -f1)"
echo "$OUTPUT"
