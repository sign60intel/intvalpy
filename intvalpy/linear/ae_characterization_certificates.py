"""Certificates for Shary §5.1 AE-solution-set characterizations.

The quantifier definition and the extremal inequalities of theorem 5.1.2 are
checked on finite samples.  The strictly one-sided implication of theorem 5.1.2
is preserved: a grid never proves the converse when existential parameters are
shared between equations.
"""

from dataclasses import dataclass
from typing import Tuple

import numpy as np

from .ae_uncertainty import AEDecomposition, AEUncertaintyDistribution, split_ae_parameters
from .ae_system_utils import (
    center_radius_system,
    interval_endpoints,
    point_array,
    sample_uniform_matrix,
    sample_uniform_vector,
    system_endpoints,
)
from .regularity import as_interval_matrix
from .solution_set_enumeration import as_interval_vector


@dataclass(frozen=True)
class QuantifierMembershipResult:
    """Sampled quantifier check for one candidate point."""

    candidate: np.ndarray
    sampled_adversarial_systems: int
    admissible_samples: int
    maximum_violation: float
    distribution_decomposes_system: bool
    is_certified: bool


@dataclass(frozen=True)
class ExtremalInequalityResult:
    """Finite-grid evaluation of the extremal inequalities (5.1)."""

    candidate: np.ndarray
    sampled_minima: np.ndarray
    sampled_maxima: np.ndarray
    residual_margin: np.ndarray
    inequalities_satisfied: bool
    separable_existential_parameters: bool
    equality_theorem_applicable: bool
    is_certified: bool


def _ae_pieces(
    matrix: object, right_hand_side: object, distribution: AEUncertaintyDistribution
):
    decomposition = split_ae_parameters(matrix, right_hand_side, distribution)
    return decomposition, system_endpoints(
        decomposition.a_forall, decomposition.b_forall
    ), system_endpoints(decomposition.a_exists, decomposition.b_exists)


def quantifier_membership_certificate(
    matrix: object,
    right_hand_side: object,
    distribution: AEUncertaintyDistribution,
    point: object,
    sample_count: int = 64,
    seed: int = 5117,
    tolerance: float = 1e-12,
) -> QuantifierMembershipResult:
    """Check the quantifier predicate on sampled adversarial parameters.

    For every sampled universal system the certificate verifies that the
    required right-hand side lies in the interval attainable from the
    existential coefficients and right-hand side, which is theorem 5.2.2 in
    interval form.
    """
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    if tolerance < 0.0 or not np.isfinite(tolerance):
        raise ValueError('tolerance must be finite and nonnegative')

    decomposition, (forall_lower, forall_upper, forall_b_lower, forall_b_upper), (
        exists_lower,
        exists_upper,
        exists_b_lower,
        exists_b_upper,
    ) = _ae_pieces(matrix, right_hand_side, distribution)
    dimension = forall_lower.shape[0]
    candidate = point_array(point, dimension)

    exists_interval_matrix = as_interval_matrix(decomposition.a_exists)
    exists_interval_rhs = as_interval_vector(decomposition.b_exists)
    attainable_interval = exists_interval_rhs - exists_interval_matrix @ candidate
    attainable_lower, attainable_upper = interval_endpoints(attainable_interval)
    attainable_lower = attainable_lower.reshape(-1)
    attainable_upper = attainable_upper.reshape(-1)

    generator = np.random.default_rng(seed)
    admissible = 0
    maximum_violation = 0.0
    for _ in range(sample_count):
        universal_matrix = sample_uniform_matrix(
            forall_lower, forall_upper, generator
        )
        universal_rhs = sample_uniform_vector(
            forall_b_lower, forall_b_upper, generator
        )
        target = universal_rhs - universal_matrix @ candidate
        violation = float(
            np.max(
                np.maximum(attainable_lower - target, target - attainable_upper)
            )
        )
        maximum_violation = max(maximum_violation, violation)
        if violation <= tolerance:
            admissible += 1

    original_lower_a, original_upper_a, original_lower_b, original_upper_b = (
        system_endpoints(matrix, right_hand_side)
    )
    decomposes = bool(
        np.all(
            np.abs(
                forall_lower + exists_lower - original_lower_a
            ) <= tolerance
        )
        and np.all(
            np.abs(forall_upper + exists_upper - original_upper_a) <= tolerance
        )
        and np.all(
            np.abs(forall_b_lower + exists_b_lower - original_lower_b) <= tolerance
        )
        and np.all(
            np.abs(forall_b_upper + exists_b_upper - original_upper_b) <= tolerance
        )
    )
    return QuantifierMembershipResult(
        candidate=candidate,
        sampled_adversarial_systems=sample_count,
        admissible_samples=admissible,
        maximum_violation=maximum_violation,
        distribution_decomposes_system=decomposes,
        is_certified=bool(admissible == sample_count and decomposes),
    )


def extremal_inequality_certificate(
    matrix: object,
    right_hand_side: object,
    distribution: AEUncertaintyDistribution,
    point: object,
    sample_count: int = 48,
    seed: int = 6197,
    tolerance: float = 1e-12,
) -> ExtremalInequalityResult:
    """Evaluate theorem 5.1.2's inequalities on a sampled AE system.

    ``equality_theorem_applicable`` records the separability condition under
    which the theorem's inclusion becomes equality.  It is false for the usual
    linear systems where one existential coefficient column affects several
    equations, so no converse claim is made there.
    """
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    if tolerance < 0.0 or not np.isfinite(tolerance):
        raise ValueError('tolerance must be finite and nonnegative')

    decomposition, forall, exists = _ae_pieces(matrix, right_hand_side, distribution)
    forall_lower, forall_upper, forall_b_lower, forall_b_upper = forall
    exists_lower, exists_upper, exists_b_lower, exists_b_upper = exists
    dimension = forall_lower.shape[0]
    candidate = point_array(point, dimension)

    center_a, radius_a, center_b, radius_b = center_radius_system(matrix, right_hand_side)
    a_forall_center, a_forall_radius, b_forall_center, b_forall_radius = forall
    if forall_b_lower.shape[0] != dimension:
        raise ValueError('decomposed right-hand side has the wrong dimension')
    # Recompute midpoint/radius of the decomposed pieces directly from endpoints.
    a_forall_center = (forall_lower + forall_upper) / 2.0
    a_forall_radius = (forall_upper - forall_lower) / 2.0
    b_forall_center = (forall_b_lower + forall_b_upper) / 2.0
    b_forall_radius = (forall_b_upper - forall_b_lower) / 2.0
    a_exists_center = (exists_lower + exists_upper) / 2.0
    a_exists_radius = (exists_upper - exists_lower) / 2.0
    b_exists_center = (exists_b_lower + exists_b_upper) / 2.0
    b_exists_radius = (exists_b_upper - exists_b_lower) / 2.0

    residual = (
        a_exists_radius - a_forall_radius
    ) @ np.abs(candidate) + (b_exists_radius - b_forall_radius)
    left_side = np.abs(center_a @ candidate - center_b)
    residual_margin = residual - left_side

    generator = np.random.default_rng(seed)
    sampled_minima = np.full(dimension, np.inf)
    sampled_maxima = np.full(dimension, -np.inf)
    for _ in range(sample_count):
        universal_matrix = sample_uniform_matrix(
            forall_lower, forall_upper, generator
        )
        universal_rhs = sample_uniform_vector(
            forall_b_lower, forall_b_upper, generator
        )
        existential_matrix = sample_uniform_matrix(
            exists_lower, exists_upper, generator
        )
        existential_rhs = sample_uniform_vector(
            exists_b_lower, exists_b_upper, generator
        )
        expression = existential_matrix @ candidate - existential_rhs
        sampled_minima = np.minimum(sampled_minima, expression)
        sampled_maxima = np.maximum(sampled_maxima, expression)

    existential_columns = np.nonzero(
        np.any((exists_lower != 0.0) | (exists_upper != 0.0), axis=0)
    )[0]
    separable = all(
        np.count_nonzero(
            np.any(
                (exists_lower[:, column] != 0.0)
                | (exists_upper[:, column] != 0.0)
            )
        )
        <= 1
        for column in existential_columns
    )
    inequalities_satisfied = bool(np.all(residual_margin >= -tolerance))
    original_lower_a, original_upper_a, original_lower_b, original_upper_b = (
        system_endpoints(matrix, right_hand_side)
    )
    decomposes = bool(
        np.all(np.abs(forall_lower + exists_lower - original_lower_a) <= tolerance)
        and np.all(np.abs(forall_upper + exists_upper - original_upper_a) <= tolerance)
        and np.all(np.abs(forall_b_lower + exists_b_lower - original_lower_b) <= tolerance)
        and np.all(np.abs(forall_b_upper + exists_b_upper - original_upper_b) <= tolerance)
    )
    return ExtremalInequalityResult(
        candidate=candidate,
        sampled_minima=sampled_minima,
        sampled_maxima=sampled_maxima,
        residual_margin=residual_margin,
        inequalities_satisfied=inequalities_satisfied,
        separable_existential_parameters=bool(separable),
        equality_theorem_applicable=bool(separable and inequalities_satisfied),
        is_certified=bool(inequalities_satisfied and decomposes),
    )
