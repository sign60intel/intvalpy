"""Small independent checker for proof-carrying certificates.

The checker deliberately imports only the Python standard library. Solvers and
business-logic modules produce proof terms; they never decide whether a
certificate is accepted. Every fact that ``PreconditioningCertificate`` claims
is recomputed here from the proof term.

The preconditioning proof is a Collatz--Wielandt witness for the nonnegative
matrix ``C = |I - Λ·mid A| + |Λ|·rad A`` together with the data needed to
re-enumerate vertex solutions. For ``v > 0`` and ``C v <= r v`` the bound
``ρ(C) <= r`` follows without calling a spectral routine.
"""

from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import isfinite
from typing import Any, Dict, List, Optional, Sequence, Tuple


__all__ = [
    'CERTIFICATE_CHECKER_VERSION',
    'PRECONDITIONING_CLAIM',
    'EXISTENCE_UNIQUENESS_CLAIM',
    'OETTLI_MEMBERSHIP_CLAIM',
    'CERTIFICATE_CHECK_TOLERANCE',
    'Certificate',
    'CertificateCheck',
    'canonical_digest',
    'check_certificate',
    'check_preconditioning_proof',
    'check_existence_proof',
    'check_oettli_proof',
]


CERTIFICATE_CHECKER_VERSION = '1.0.0'
PRECONDITIONING_CLAIM = 'preconditioning.solution_set_inclusion.v1'
EXISTENCE_UNIQUENESS_CLAIM = 'existence.krawczyk_uniqueness.v1'
OETTLI_MEMBERSHIP_CLAIM = 'oettli.membership.v1'
CERTIFICATE_CHECK_TOLERANCE = 1e-12

_PRECONDITIONING_STRATEGIES = frozenset(
    ('inverse_midpoint', 'diagonal_dev', 'identity', 'custom')
)


@dataclass(frozen=True)
class Certificate:
    """A claim joined to its proof and to the checker that validates it."""

    claim: str
    proof: Any
    checker_version: str
    inputs_hash: str


@dataclass(frozen=True)
class CertificateCheck:
    """Result of an independent certificate check."""

    is_valid: bool
    errors: Tuple[str, ...] = ()
    claim_holds: bool = True

    def __bool__(self) -> bool:
        return self.is_valid and self.claim_holds


def _plain(value: Any) -> Any:
    """Reduce array-like inputs to JSON-compatible Python values."""
    if isinstance(value, bool) or value is None or isinstance(value, (str, int)):
        return value
    if isinstance(value, float):
        return value
    if hasattr(value, 'tolist'):
        return _plain(value.tolist())
    if hasattr(value, 'item'):
        return _plain(value.item())
    if isinstance(value, dict):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    raise TypeError(f'cannot canonicalize {type(value).__name__}')


def canonical_digest(value: Any) -> str:
    """Return a stable SHA-256 digest of a canonical JSON representation."""
    encoded = json.dumps(
        _plain(value),
        sort_keys=True,
        separators=(',', ':'),
        allow_nan=False,
    )
    return sha256(encoded.encode('utf-8')).hexdigest()


def _finite_number(value: Any) -> Optional[float]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = float(value)
    return number if isfinite(number) else None


def _matrix(value: Any, rows: Optional[int] = None, columns: Optional[int] = None):
    """Validate a finite rectangular matrix and return it as plain floats."""
    if not isinstance(value, (list, tuple)) and hasattr(value, 'tolist'):
        value = value.tolist()
    if not isinstance(value, (list, tuple)) or not value:
        return None
    result = []
    for row in value:
        if not isinstance(row, (list, tuple)) or len(row) != len(value[0]):
            return None
        parsed_row = [_finite_number(item) for item in row]
        if any(item is None for item in parsed_row):
            return None
        result.append([float(item) for item in parsed_row])
    if rows is not None and len(result) != rows:
        return None
    if columns is not None and len(result[0]) != columns:
        return None
    return result


def _vector(value: Any, length: Optional[int] = None) -> Optional[List[float]]:
    if not isinstance(value, (list, tuple)) and hasattr(value, 'tolist'):
        value = value.tolist()
    if not isinstance(value, (list, tuple)) or not value:
        return None
    parsed = [_finite_number(item) for item in value]
    if any(item is None for item in parsed):
        return None
    if length is not None and len(parsed) != length:
        return None
    return [float(item) for item in parsed]


def _matrix_product(matrix: Sequence[Sequence[float]], vector: Sequence[float]) -> List[float]:
    return [
        sum(row[index] * vector[index] for index in range(len(vector)))
        for row in matrix
    ]


def _solve_point_system(
    matrix: Sequence[Sequence[float]],
    right_hand_side: Sequence[float],
) -> Optional[List[float]]:
    """Solve a small point system with partial pivoting; return None if singular."""
    dimension = len(right_hand_side)
    augmented = [
        [float(item) for item in matrix[row]] + [float(right_hand_side[row])]
        for row in range(dimension)
    ]
    for column in range(dimension):
        scale = max(abs(augmented[row][column]) for row in range(column, dimension))
        if scale == 0.0:
            return None
        pivot_row = max(
            range(column, dimension),
            key=lambda row: abs(augmented[row][column]),
        )
        if abs(augmented[pivot_row][column]) <= 1e-14 * scale:
            return None
        augmented[column], augmented[pivot_row] = augmented[pivot_row], augmented[column]
        pivot = augmented[column][column]
        for row in range(column + 1, dimension):
            factor = augmented[row][column] / pivot
            if factor == 0.0:
                continue
            for index in range(column, dimension + 1):
                augmented[row][index] -= factor * augmented[column][index]
    solution = [0.0] * dimension
    for row in range(dimension - 1, -1, -1):
        residual = augmented[row][dimension] - sum(
            augmented[row][column] * solution[column]
            for column in range(row + 1, dimension)
        )
        solution[row] = residual / augmented[row][row]
    if any(not isfinite(value) for value in solution):
        return None
    return solution


def _vertex_solutions(inputs: Dict[str, Any]) -> List[List[float]]:
    center = inputs['center']
    radius = inputs['radius']
    rhs_center = inputs['rhs_center']
    rhs_radius = inputs['rhs_radius']
    dimension = len(center)
    solutions = []
    for matrix_signs in product((-1.0, 1.0), repeat=dimension * dimension):
        point_matrix = [
            [
                center[row][column]
                + matrix_signs[row * dimension + column] * radius[row][column]
                for column in range(dimension)
            ]
            for row in range(dimension)
        ]
        for rhs_signs in product((-1.0, 1.0), repeat=dimension):
            point_rhs = [
                rhs_center[row] + rhs_signs[row] * rhs_radius[row]
                for row in range(dimension)
            ]
            solution = _solve_point_system(point_matrix, point_rhs)
            if solution is not None:
                solutions.append(solution)
    return solutions


def _is_united_solution(
    center: Sequence[Sequence[float]],
    radius: Sequence[Sequence[float]],
    rhs_center: Sequence[float],
    rhs_radius: Sequence[float],
    point: Sequence[float],
    tolerance: float,
) -> bool:
    absolute_point = [abs(value) for value in point]
    for row in range(len(center)):
        left = abs(
            sum(center[row][column] * point[column] for column in range(len(point)))
            - rhs_center[row]
        )
        right = (
            sum(radius[row][column] * absolute_point[column] for column in range(len(point)))
            + rhs_radius[row]
        )
        if left > right + tolerance:
            return False
    return True


def _witness_counts(
    source: Dict[str, Any],
    target: Dict[str, Any],
    tolerance: float,
) -> Tuple[int, int]:
    solutions = _vertex_solutions(source)
    failures = sum(
        not _is_united_solution(
            target['center'],
            target['radius'],
            target['rhs_center'],
            target['rhs_radius'],
            point,
            tolerance,
        )
        for point in solutions
    )
    return len(solutions), int(failures)


def _same_numbers(expected: Sequence[float], actual: Any) -> bool:
    parsed = _vector(actual, len(expected))
    if parsed is None:
        return False
    tolerance = CERTIFICATE_CHECK_TOLERANCE
    return all(
        abs(left - right) <= tolerance * (1.0 + abs(left))
        for left, right in zip(expected, parsed)
    )


def _same_matrices(expected: Sequence[Sequence[float]], actual: Any) -> bool:
    parsed = _matrix(actual, len(expected), len(expected[0]))
    if parsed is None:
        return False
    tolerance = CERTIFICATE_CHECK_TOLERANCE
    return all(
        abs(left - right) <= tolerance * (1.0 + abs(left))
        for expected_row, actual_row in zip(expected, parsed)
        for left, right in zip(expected_row, actual_row)
    )


def check_certificate(
    certificate: Certificate,
    expected_claim: str,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Check the generic envelope shared by all proof-carrying certificates."""
    errors: List[str] = []
    if getattr(certificate, 'claim', None) != expected_claim:
        errors.append('claim does not match the expected claim')
    if getattr(certificate, 'checker_version', None) != CERTIFICATE_CHECKER_VERSION:
        errors.append('checker version is incompatible')
    proof = getattr(certificate, 'proof', None)
    if not isinstance(proof, dict):
        errors.append('proof must be a dictionary')
        return CertificateCheck(False, tuple(errors), False)
    if 'inputs' not in proof:
        errors.append('proof has no inputs')
        return CertificateCheck(False, tuple(errors), False)
    try:
        digest = canonical_digest(proof['inputs'])
    except (TypeError, ValueError):
        errors.append('proof inputs cannot be canonicalized')
        return CertificateCheck(False, tuple(errors), False)
    if getattr(certificate, 'inputs_hash', None) != digest:
        errors.append('inputs hash does not match the proof inputs')
    if expected_inputs_hash is not None and getattr(
        certificate, 'inputs_hash', None
    ) != expected_inputs_hash:
        errors.append('inputs hash does not match the expected inputs')
    return CertificateCheck(not errors, tuple(errors))


def check_preconditioning_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute every claimed preconditioning fact from the proof term."""
    envelope = check_certificate(
        certificate, PRECONDITIONING_CLAIM, expected_inputs_hash
    )
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    required = (
        'preconditioner',
        'condition_matrix',
        'spectral_radius_bound',
        'collatz_vector',
        'is_diagonal',
        'witness_checks_enabled',
        'inclusion_witnesses',
        'inclusion_failures',
        'reverse_witnesses',
        'reverse_failures',
    )
    for key in required:
        if key not in proof:
            errors.append(f'proof is missing {key}')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    inputs = proof['inputs']
    center = _matrix(inputs.get('center'))
    radius = _matrix(inputs.get('radius'))
    rhs_center = _vector(inputs.get('rhs_center'))
    rhs_radius = _vector(inputs.get('rhs_radius'))
    if center is None or len(center) != len(center[0]):
        errors.append('inputs must contain a square center matrix')
    if radius is None or center is None or _matrix(radius, len(center), len(center)) is None:
        errors.append('inputs radius must match the center matrix')
    if rhs_center is None or center is None or len(rhs_center) != len(center):
        errors.append('inputs right-hand side center has the wrong dimension')
    if rhs_radius is None or center is None or len(rhs_radius) != len(center):
        errors.append('inputs right-hand side radius has the wrong dimension')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert center is not None and radius is not None
    assert rhs_center is not None and rhs_radius is not None
    if any(value < 0.0 for row in radius for value in row):
        errors.append('matrix radii must be nonnegative')
    if any(value < 0.0 for value in rhs_radius):
        errors.append('right-hand side radii must be nonnegative')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    dimension = len(center)
    preconditioner = _matrix(proof['preconditioner'], dimension, dimension)
    if preconditioner is None:
        errors.append('proof preconditioner has the wrong shape or nonfinite entries')
        if errors:
            return CertificateCheck(False, tuple(errors), False)
    assert preconditioner is not None

    transformed_center = [
        [
            sum(preconditioner[row][index] * center[index][column]
                for index in range(dimension))
            for column in range(dimension)
        ]
        for row in range(dimension)
    ]
    transformed_radius = [
        [
            sum(abs(preconditioner[row][index]) * radius[index][column]
                for index in range(dimension))
            for column in range(dimension)
        ]
        for row in range(dimension)
    ]
    transformed_rhs_center = _matrix_product(preconditioner, rhs_center)
    transformed_rhs_radius = [
        sum(abs(preconditioner[row][index]) * rhs_radius[index]
            for index in range(dimension))
        for row in range(dimension)
    ]
    condition = [
        [
            abs((1.0 if row == column else 0.0) - transformed_center[row][column])
            + transformed_radius[row][column]
            for column in range(dimension)
        ]
        for row in range(dimension)
    ]
    if not _same_matrices(condition, proof['condition_matrix']):
        errors.append('condition matrix does not match the proof inputs')
    if not _same_matrices(preconditioner, getattr(certificate, 'preconditioner', None)):
        errors.append('certificate preconditioner does not match the proof')
    if not _same_matrices(condition, getattr(certificate, 'condition_matrix', None)):
        errors.append('certificate condition matrix does not match the proof')

    bound = _finite_number(proof['spectral_radius_bound'])
    certificate_bound = _finite_number(
        getattr(certificate, 'spectral_radius_bound', None)
    )
    if bound is None or bound < 0.0:
        errors.append('spectral radius bound must be finite and nonnegative')
    if certificate_bound is None or abs(certificate_bound - float(bound or 0.0)) > 1e-12:
        errors.append('certificate spectral bound does not match the proof')
    collatz_vector = _vector(proof['collatz_vector'], dimension)
    if collatz_vector is None or any(value <= 0.0 for value in collatz_vector):
        errors.append('Collatz witness must be a positive finite vector')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert bound is not None and collatz_vector is not None
    products = _matrix_product(condition, collatz_vector)
    slack = CERTIFICATE_CHECK_TOLERANCE * (1.0 + abs(bound))
    for row in range(dimension):
        if products[row] > bound * collatz_vector[row] + slack:
            errors.append('Collatz witness does not prove the spectral bound')

    recomputed_diagonal = all(
        preconditioner[row][column] == 0.0
        for row in range(dimension)
        for column in range(dimension)
        if row != column
    )
    if bool(proof['is_diagonal']) != recomputed_diagonal:
        errors.append('diagonal flag does not match the preconditioner')
    if bool(getattr(certificate, 'is_diagonal', None)) != recomputed_diagonal:
        errors.append('certificate diagonal flag does not match the proof')
    recomputed_applicable = bound < 1.0
    if bool(getattr(certificate, 'is_applicable', None)) != recomputed_applicable:
        errors.append('applicability flag does not match the spectral bound')

    strategy = getattr(certificate, 'strategy', None)
    if strategy not in _PRECONDITIONING_STRATEGIES:
        errors.append('unknown preconditioning strategy')

    witness_checks_enabled = bool(proof['witness_checks_enabled'])
    if bool(getattr(certificate, 'witness_checks_enabled', None)) != witness_checks_enabled:
        errors.append('witness flag does not match the proof')
    if witness_checks_enabled:
        target = {
            'center': transformed_center,
            'radius': transformed_radius,
            'rhs_center': transformed_rhs_center,
            'rhs_radius': transformed_rhs_radius,
        }
        inclusion_counts = _witness_counts(inputs, target, CERTIFICATE_CHECK_TOLERANCE)
        reverse_counts = (
            _witness_counts(target, inputs, CERTIFICATE_CHECK_TOLERANCE)
            if recomputed_diagonal else (0, 0)
        )
    else:
        inclusion_counts = (0, 0)
        reverse_counts = (0, 0)

    fields = (
        ('inclusion_witnesses', inclusion_counts[0]),
        ('inclusion_failures', inclusion_counts[1]),
        ('reverse_witnesses', reverse_counts[0]),
        ('reverse_failures', reverse_counts[1]),
    )
    for field, expected in fields:
        if proof[field] != expected:
            errors.append(f'proof {field} does not match recomputation')
        if getattr(certificate, field, None) != expected:
            errors.append(f'certificate {field} does not match recomputation')

    recomputed_inclusion = inclusion_counts[1] == 0
    if bool(getattr(certificate, 'is_inclusion_verified', None)) != recomputed_inclusion:
        errors.append('inclusion flag does not match witness failures')
    recomputed_preservation = recomputed_diagonal and reverse_counts[1] == 0
    if bool(getattr(certificate, 'preserves_solution_set', None)) != recomputed_preservation:
        errors.append('solution-set preservation flag does not match witnesses')

    claim_holds = recomputed_applicable and recomputed_inclusion
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def _fraction(value: Any) -> Optional[Fraction]:
    number = _finite_number(value)
    return None if number is None else Fraction(number)


def _fraction_interval(value: Any) -> Optional[Tuple[Fraction, Fraction]]:
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        return None
    lower = _fraction(value[0])
    upper = _fraction(value[1])
    if lower is None or upper is None or lower > upper:
        return None
    return lower, upper


def _fraction_interval_vector(value: Any) -> Optional[List[Tuple[Fraction, Fraction]]]:
    if not isinstance(value, (list, tuple)) or not value:
        return None
    result = [_fraction_interval(item) for item in value]
    if any(item is None for item in result):
        return None
    return list(result)


def _fraction_interval_matrix(value: Any) -> Optional[List[List[Tuple[Fraction, Fraction]]]]:
    if not isinstance(value, (list, tuple)) or not value:
        return None
    width = len(value[0]) if isinstance(value[0], (list, tuple)) else 0
    if width == 0:
        return None
    result = []
    for row in value:
        if not isinstance(row, (list, tuple)) or len(row) != width:
            return None
        parsed_row = [_fraction_interval(item) for item in row]
        if any(item is None for item in parsed_row):
            return None
        result.append(list(parsed_row))
    return result


def _fraction_point_matrix(value: Any) -> Optional[List[List[Fraction]]]:
    parsed = _matrix(value)
    if parsed is None:
        return None
    return [[Fraction(item) for item in row] for row in parsed]


def _nonsingular(matrix: Sequence[Sequence[Fraction]]) -> bool:
    """Decide nonsingularity exactly over the rationals."""
    dimension = len(matrix)
    rows = [list(row) for row in matrix]
    for column in range(dimension):
        pivot_row = next(
            (row for row in range(column, dimension) if rows[row][column] != 0),
            None,
        )
        if pivot_row is None:
            return False
        rows[column], rows[pivot_row] = rows[pivot_row], rows[column]
        pivot = rows[column][column]
        for row in range(column + 1, dimension):
            factor = rows[row][column] / pivot
            if factor == 0:
                continue
            for index in range(column, dimension):
                rows[row][index] -= factor * rows[column][index]
    return True


def _interval_add(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    return left[0] + right[0], left[1] + right[1]


def _interval_sub(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    return left[0] - right[1], left[1] - right[0]


def _interval_mul(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    products = (
        left[0] * right[0],
        left[0] * right[1],
        left[1] * right[0],
        left[1] * right[1],
    )
    return min(products), max(products)


def _interval_scale(
    scalar: Fraction,
    interval: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    if scalar >= 0:
        return scalar * interval[0], scalar * interval[1]
    return scalar * interval[1], scalar * interval[0]


def _interval_sum(
    intervals: Sequence[Tuple[Fraction, Fraction]],
) -> Tuple[Fraction, Fraction]:
    result = (Fraction(0), Fraction(0))
    for interval in intervals:
        result = _interval_add(result, interval)
    return result


def _interval_contains(
    outer: Tuple[Fraction, Fraction],
    inner: Tuple[Fraction, Fraction],
) -> bool:
    return outer[0] <= inner[0] and inner[1] <= outer[1]


def _interval_strictly_inside(
    inner: Tuple[Fraction, Fraction],
    outer: Tuple[Fraction, Fraction],
) -> bool:
    return outer[0] < inner[0] and inner[1] < outer[1]


def check_existence_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Krawczyk image with exact rational interval arithmetic."""
    envelope = check_certificate(
        certificate, EXISTENCE_UNIQUENESS_CLAIM, expected_inputs_hash
    )
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    required = ('inputs', 'operator_enclosure')
    for key in required:
        if key not in proof:
            errors.append(f'proof is missing {key}')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    inputs = proof['inputs']
    box = _fraction_interval_vector(inputs.get('box'))
    jacobian_box = _fraction_interval_matrix(inputs.get('jacobian_box'))
    residual_center = _fraction_interval_vector(inputs.get('residual_center'))
    center_values = _vector(inputs.get('center'))
    preconditioner = _fraction_point_matrix(inputs.get('preconditioner'))
    operator = _fraction_interval_vector(proof['operator_enclosure'])

    if box is None or not box:
        errors.append('proof box must be a nonempty interval vector')
    if center_values is None or box is not None and len(center_values) != len(box):
        errors.append('proof center has the wrong dimension')
    if residual_center is None or box is not None and len(residual_center) != len(box):
        errors.append('residual center has the wrong dimension')
    if operator is None or box is not None and len(operator) != len(box):
        errors.append('operator enclosure has the wrong dimension')
    if preconditioner is None or box is not None and (
        len(preconditioner) != len(box)
        or any(len(row) != len(box) for row in preconditioner)
    ):
        errors.append('preconditioner has the wrong shape')
    if jacobian_box is None or box is not None and (
        len(jacobian_box) != len(box)
        or any(len(row) != len(box) for row in jacobian_box)
    ):
        errors.append('Jacobian enclosure has the wrong shape')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert box is not None and center_values is not None
    assert residual_center is not None and operator is not None
    assert preconditioner is not None and jacobian_box is not None

    centers = [_fraction(value) for value in center_values]
    if any(value is None for value in centers):
        errors.append('proof center must contain finite numbers')
        return CertificateCheck(False, tuple(errors), False)
    assert all(value is not None for value in centers)
    center_points = [Fraction(value) for value in centers if value is not None]

    for index, point in enumerate(center_points):
        if not _interval_contains(box[index], (point, point)):
            errors.append('proof center lies outside the box')
            break
    if not _nonsingular(preconditioner):
        errors.append('preconditioner is singular')

    dimension = len(box)
    width_matrix = []
    for row in range(dimension):
        width_row = []
        for column in range(dimension):
            products = []
            for index in range(dimension):
                scalar = -preconditioner[row][index]
                products.append(_interval_scale(scalar, jacobian_box[index][column]))
            identity = (Fraction(1), Fraction(1)) if row == column else (Fraction(0), Fraction(0))
            width_row.append(_interval_add(identity, _interval_sum(products)))
        width_matrix.append(width_row)

    box_offsets = [
        _interval_sub(box[index], (center_points[index], center_points[index]))
        for index in range(dimension)
    ]
    preconditioned_residual = []
    for row in range(dimension):
        terms = [
            _interval_scale(preconditioner[row][column], residual_center[column])
            for column in range(dimension)
        ]
        preconditioned_residual.append(_interval_sum(terms))

    recomputed_operator = []
    for row in range(dimension):
        correction_terms = [
            _interval_mul(width_matrix[row][column], box_offsets[column])
            for column in range(dimension)
        ]
        value = _interval_add(
            (center_points[row], center_points[row]),
            _interval_sub(
                (Fraction(0), Fraction(0)), preconditioned_residual[row]
            ),
        )
        recomputed_operator.append(_interval_add(value, _interval_sum(correction_terms)))

    for index in range(dimension):
        if not _interval_contains(operator[index], recomputed_operator[index]):
            errors.append('operator enclosure does not contain the recomputed Krawczyk image')
            break

    claim_holds = all(
        _interval_strictly_inside(operator[index], box[index])
        for index in range(dimension)
    ) and _nonsingular(preconditioner)
    if bool(getattr(certificate, 'has_solution', None)) != claim_holds:
        errors.append('has_solution flag does not match the checked claim')
    if bool(getattr(certificate, 'is_unique', None)) != claim_holds:
        errors.append('is_unique flag does not match the checked claim')

    return CertificateCheck(not errors, tuple(errors), claim_holds)


def _fraction_point(value: Any) -> Optional[List[Fraction]]:
    parsed = _vector(value)
    if parsed is None:
        return None
    result = [_fraction(item) for item in parsed]
    if any(item is None for item in result):
        return None
    return [item for item in result if item is not None]


def check_oettli_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute Oettli residuals exactly from the proof inputs."""
    envelope = check_certificate(
        certificate, OETTLI_MEMBERSHIP_CLAIM, expected_inputs_hash
    )
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    if 'inputs' not in proof:
        return CertificateCheck(False, ('proof has no inputs',), False)
    inputs = proof['inputs']
    center = _matrix(inputs.get('center_matrix'))
    radius = _matrix(inputs.get('radius_matrix'))
    rhs_center = _vector(inputs.get('rhs_center'))
    rhs_radius = _vector(inputs.get('rhs_radius'))
    point = _vector(inputs.get('point'))
    kind = inputs.get('solution_set_kind')
    tolerance = _finite_number(inputs.get('tolerance'))

    valid_kinds = ('united', 'tolerance', 'controlled')
    if kind not in valid_kinds:
        errors.append('unknown solution set kind')
    if tolerance is None or tolerance < 0.0:
        errors.append('tolerance must be finite and nonnegative')
    if center is None or not center or len(center) != len(center[0]):
        errors.append('center matrix must be square and nonempty')
    dimension = len(center) if center is not None else 0
    if radius is None or center is not None and _matrix(radius, dimension, dimension) is None:
        errors.append('radius matrix must match the center matrix')
    if rhs_center is None or center is not None and len(rhs_center) != dimension:
        errors.append('right-hand side center has the wrong dimension')
    if rhs_radius is None or center is not None and len(rhs_radius) != dimension:
        errors.append('right-hand side radius has the wrong dimension')
    if point is None or center is not None and len(point) != dimension:
        errors.append('point has the wrong dimension')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert center is not None and radius is not None
    assert rhs_center is not None and rhs_radius is not None and point is not None
    assert tolerance is not None and kind in valid_kinds

    if any(value < 0.0 for row in radius for value in row):
        errors.append('matrix radii must be nonnegative')
    if any(value < 0.0 for value in rhs_radius):
        errors.append('right-hand side radii must be nonnegative')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    center_fraction = [[Fraction(value) for value in row] for row in center]
    radius_fraction = [[Fraction(value) for value in row] for row in radius]
    rhs_center_fraction = [Fraction(value) for value in rhs_center]
    rhs_radius_fraction = [Fraction(value) for value in rhs_radius]
    point_fraction = [Fraction(value) for value in point]
    absolute_point = [abs(value) for value in point_fraction]
    tolerance_fraction = Fraction(tolerance)

    left_side = []
    right_side = []
    for row in range(dimension):
        residual = abs(
            sum(
                center_fraction[row][column] * point_fraction[column]
                for column in range(dimension)
            )
            - rhs_center_fraction[row]
        )
        weighted_radius = sum(
            radius_fraction[row][column] * absolute_point[column]
            for column in range(dimension)
        )
        left_side.append(residual)
        if kind == 'united':
            right_side.append(weighted_radius + rhs_radius_fraction[row])
        elif kind == 'tolerance':
            right_side.append(rhs_radius_fraction[row] - weighted_radius)
        else:
            right_side.append(weighted_radius - rhs_radius_fraction[row])

    if 'left_side' in proof:
        claimed_left = _fraction_point(proof['left_side'])
        if claimed_left is None or len(claimed_left) != dimension:
            errors.append('proof left side has the wrong shape')
        else:
            comparison_slack = Fraction(1, 10 ** 9)
            for row in range(dimension):
                if abs(claimed_left[row] - left_side[row]) > comparison_slack * (
                    1 + abs(left_side[row])
                ):
                    errors.append('proof left side does not match recomputation')
                    break
    if 'right_side' in proof:
        claimed_right = _fraction_point(proof['right_side'])
        if claimed_right is None or len(claimed_right) != dimension:
            errors.append('proof right side has the wrong shape')
        else:
            comparison_slack = Fraction(1, 10 ** 9)
            for row in range(dimension):
                if abs(claimed_right[row] - right_side[row]) > comparison_slack * (
                    1 + abs(right_side[row])
                ):
                    errors.append('proof right side does not match recomputation')
                    break

    claim_holds = all(
        left_side[row] <= right_side[row] + tolerance_fraction
        for row in range(dimension)
    )
    if kind in ('tolerance', 'controlled'):
        claim_holds = claim_holds and all(
            right_side[row] >= -tolerance_fraction for row in range(dimension)
        )
    if bool(getattr(certificate, 'is_member', None)) != claim_holds:
        errors.append('membership flag does not match recomputation')

    return CertificateCheck(not errors, tuple(errors), claim_holds)
