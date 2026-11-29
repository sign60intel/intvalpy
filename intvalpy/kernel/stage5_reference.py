"""Python binding for the Stage 5 extracted reference kernel.

The Lean module ``proofs/kernel/Stage5Reference.lean`` proves that the integer
mirror defined in ``proofs/kernel/Stage5Mirror.lean`` agrees with the Stage 3
outward rounding specification, and that its two exported ``Int64`` entry points
match that proved mirror. This module provides:

  * a pure-Python exact reference (``reference_rounding``) with no native code;
  * an optional ctypes binding (``Stage5ReferenceBinding``) to the extracted
    shared library built by ``proofs/build_stage5_reference.sh``;
  * certificate helpers re-exported from the independent proof checker.

Non-claims: the binding is a reference oracle for finite rational formats, not
compiled IEEE-754, not the Cython kernel, and not a machine-checked binary. The
native library is only loaded when a caller supplies or discovers a built
artifact; importing this module never builds or downloads anything.
"""

import ctypes
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import math
import os
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from .proof_carrying import KERNEL_STAGE5_REFERENCE_CLAIM
from .proof_carrying import STAGE5_NATIVE_BUILD_PIN
from .proof_carrying import Stage5NativeAttestation
from .proof_carrying import check_stage5_reference_proof
from .proof_carrying import stage5_reference_proof_facts


__all__ = [
    'STAGE5_REFERENCE_CLAIM',
    'DEFAULT_LIBRARY_NAME',
    'INT64_MIN',
    'INT64_LIMIT',
    'ReferenceFormat',
    'reference_rounding',
    'Stage5ReferenceBinding',
    'bind_library',
    'load_default_library',
    'stage5_certificate_inputs',
    'stage5_reference_proof_facts',
    'check_stage5_reference_proof',
    'STAGE5_NATIVE_BUILD_PIN',
    'Stage5NativeAttestation',
    'stage5_native_attestation',
]


STAGE5_REFERENCE_CLAIM = KERNEL_STAGE5_REFERENCE_CLAIM
DEFAULT_LIBRARY_NAME = 'libstage5_reference.so'
INT64_MIN = -(1 << 63)
INT64_LIMIT = 1 << 63

_EXPORTED_NAMES = (
    'stage5a_round_down_scaled_i64',
    'stage5a_round_up_scaled_i64',
)


@dataclass(frozen=True)
class ReferenceFormat:
    """Finite uniform dyadic format mirrored by the Stage 5 reference kernel."""

    unit_den: int
    steps: int

    def __post_init__(self) -> None:
        if isinstance(self.unit_den, bool) or not isinstance(self.unit_den, int):
            raise TypeError('unit_den must be an integer')
        if isinstance(self.steps, bool) or not isinstance(self.steps, int):
            raise TypeError('steps must be an integer')
        if self.unit_den <= 0:
            raise ValueError('unit_den must be positive')
        if self.steps <= 0:
            raise ValueError('steps must be positive')

    @property
    def unit(self) -> Fraction:
        """Quantum size as an exact rational."""
        return Fraction(1, self.unit_den)

    @property
    def limit(self) -> Fraction:
        """Largest finite magnitude of the format."""
        return Fraction(self.steps, self.unit_den)

    def contains(self, value: Fraction) -> bool:
        """Whether an exact value lies inside the finite range."""
        return -self.limit <= value <= self.limit


def _validated_arguments(
    format: ReferenceFormat, numerator: int, denominator: int
) -> Tuple[int, int, int, int]:
    """Validate arguments accepted by the exported Int64 entry points."""
    for name, value in (
        ('numerator', numerator), ('denominator', denominator),
        ('unit_den', format.unit_den), ('steps', format.steps),
    ):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(name + ' must be an integer')
        if not INT64_MIN <= value < INT64_LIMIT:
            raise ValueError(name + ' does not fit in signed Int64')
    if denominator <= 0:
        raise ValueError('denominator must be positive')
    return format.unit_den, format.steps, numerator, denominator


def reference_rounding(
    format: ReferenceFormat, numerator: int, denominator: int
) -> Tuple[int, int]:
    """Compute the scaled downward and upward endpoints with exact rationals."""
    unit_den, steps, parsed_num, parsed_den = _validated_arguments(
        format, numerator, denominator
    )
    scaled = Fraction(parsed_num, parsed_den) * unit_den
    downward = max(-steps, min(steps, math.floor(scaled)))
    upward = max(-steps, min(steps, math.ceil(scaled)))
    return downward, upward


def _as_bits(value: int) -> int:
    return value & 0xFFFFFFFFFFFFFFFF


def _from_bits(value: int) -> int:
    return value - (1 << 64) if value >= (1 << 63) else value


class Stage5ReferenceBinding:
    """ctypes wrapper around the extracted Stage 5 shared library."""

    def __init__(self, library: ctypes.CDLL):
        self._library = library
        for name in _EXPORTED_NAMES:
            function = getattr(library, name)
            function.argtypes = [ctypes.c_uint64] * 4
            function.restype = ctypes.c_uint64

    @property
    def library_path(self) -> Optional[str]:
        """Path of the loaded shared library, when the loader exposes it."""
        return getattr(self._library, '_name', None)

    def round_scaled(
        self, format: ReferenceFormat, numerator: int, denominator: int
    ) -> Tuple[int, int]:
        """Call both extracted endpoints on one exact rational value."""
        arguments = _validated_arguments(format, numerator, denominator)
        bits = [_as_bits(value) for value in arguments]
        downward = self._library.stage5a_round_down_scaled_i64(*bits)
        upward = self._library.stage5a_round_up_scaled_i64(*bits)
        return _from_bits(downward), _from_bits(upward)


def bind_library(path: Any) -> Stage5ReferenceBinding:
    """Load a Stage 5 reference library and verify its exported symbols."""
    library_path = os.fspath(path)
    library = ctypes.CDLL(library_path)
    for name in _EXPORTED_NAMES:
        if not hasattr(library, name):
            raise ValueError('missing Stage 5 export: ' + name)
    return Stage5ReferenceBinding(library)


def load_default_library() -> Optional[Stage5ReferenceBinding]:
    """Load a built library from the environment or package directory, if any."""
    configured = os.environ.get('INTVALPY_STAGE5_REFERENCE_LIBRARY')
    candidates = []
    if configured:
        candidates.append(Path(configured))
    candidates.append(Path(__file__).resolve().with_name(DEFAULT_LIBRARY_NAME))
    for candidate in candidates:
        if candidate.is_file():
            return bind_library(candidate)
    return None


def stage5_native_attestation(
    binding: Stage5ReferenceBinding,
    format: ReferenceFormat,
    numerator: int,
    denominator: int,
) -> Stage5NativeAttestation:
    """Observe one loaded native call as an out-of-band trusted attestation.

    The library bytes are hashed immediately before and immediately after the
    call so a file replaced between ``dlopen`` and execution cannot be reported
    as the loaded image. The binding must be an exact ``Stage5ReferenceBinding``
    created by ``bind_library``; importing this module never loads a library.
    """
    if type(binding) is not Stage5ReferenceBinding:
        raise TypeError('binding must be an exact Stage5ReferenceBinding')
    library_path = binding.library_path
    if type(library_path) is not str or not library_path:
        raise ValueError('binding has no observable library path')
    before = sha256(Path(library_path).read_bytes()).hexdigest()
    unit_den, steps, parsed_num, parsed_den = _validated_arguments(
        format, numerator, denominator
    )
    downward, upward = binding.round_scaled(format, numerator, denominator)
    after = sha256(Path(library_path).read_bytes()).hexdigest()
    if before != after:
        raise ValueError('native library changed during the attested call')
    return Stage5NativeAttestation(
        library_sha256=before,
        exported_symbols=tuple(_EXPORTED_NAMES),
        unit_den=unit_den,
        steps=steps,
        numerator=parsed_num,
        denominator=parsed_den,
        native_down_scaled=downward,
        native_up_scaled=upward,
    )


def stage5_certificate_inputs(
    format: ReferenceFormat, numerator: int, denominator: int
) -> Dict[str, int]:
    """Build checker inputs for the two scaled endpoints of one rational."""
    downward, upward = reference_rounding(format, numerator, denominator)
    return {
        'unit_den': format.unit_den,
        'steps': format.steps,
        'numerator': numerator,
        'denominator': denominator,
        'down_scaled': downward,
        'up_scaled': upward,
    }
