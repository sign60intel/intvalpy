"""Pure geometry builders for linear and interval linear solution sets.

This module contains neither plotting code nor hidden global state. The legacy
plotting functions in :mod:`intvalpy.linear.boundary_intervals` delegate all
computations here and pass an explicit :class:`BoundState` when they need to
reproduce the former clipping behaviour.
"""

from dataclasses import dataclass, field
from typing import Optional, Tuple

import numpy as np

from ..kernel.preprocessing import clear_zero_rows, non_repeat, unique
from ..kernel.real_intervals import INTERVAL_CLASSES
from ..kernel.utils import infinity


@dataclass
class BoundState:
    """Explicit analogue of the former module-level clipping accumulator."""

    radii: list = field(default_factory=list)

    def remember(self, radius) -> None:
        self.radii.append(float(radius))

    def clear(self) -> None:
        self.radii.clear()

    def bounds_2d(self) -> np.ndarray:
        radius = max(self.radii)
        return np.array([[-radius, -radius], [radius, radius]])

    def bounds_3d(self) -> np.ndarray:
        radius = max(self.radii)
        return np.array([
            [-radius, -radius, -radius],
            [radius, radius, radius],
        ])


@dataclass(frozen=True)
class Lineqs3DGeometry:
    """Result of a plain three-dimensional solution set construction."""

    vertices: list
    n: int


@dataclass(frozen=True)
class IntLinIncR3Geometry:
    """Result of an interval three-dimensional solution set construction."""

    vertices: list
    extrema: Tuple[float, float, float, float, float, float]


def BoundaryIntervals(A, b):
    m, n = A.shape
    S = []

    for i in range(m):
        q = [-infinity, infinity]
        si = True
        dotx = (A[i] * b[i]) / np.dot(A[i], A[i])

        p = np.array([-A[i, 1], A[i, 0]])

        for k in range(m):
            if k == i:
                continue
            Akx = np.dot(A[k], dotx)
            c = np.dot(A[k], p)

            if np.sign(c) == -1:
                tmp = (b[k] - Akx) / c
                q[1] = q[1] if q[1] <= tmp else tmp
            elif np.sign(c) == 1:
                tmp = (b[k] - Akx) / c
                q[0] = q[0] if tmp < q[0] else tmp
            else:
                if Akx < b[k]:
                    if np.dot(A[k], A[i]) > 0:
                        si = False
                        break
                    else:
                        return []

        if q[0] > q[1]:
            si = False

        # избавление от неопределённости inf * 0
        p = p + 1e-301
        if si:
            S.append(list(dotx + p * q[0]) + list(dotx + p * q[1]) + [i])

    return np.array(S)


def ParticularPoints(S, A, b):
    PP = []
    V = S[:, :2]

    binf = ~((abs(V[:, 0]) < float("inf")) & (abs(V[:, 1]) < float("inf")))

    if len(V[binf]) != 0:
        nV = 1
        for k in S[:, 4]:
            k = int(k)
            PP.append((A[k] * b[k]) / np.dot(A[k], A[k]))
    else:
        nV = 0
        PP = V

    return np.array(PP), nV, binf


def Intervals2Path(S):
    bs, bp = S[0, :2], S[0, :2]
    P = [bp]

    while len(S) > 0:
        for k in range(len(S)):
            if np.max(np.abs(bs - S[k, :2])) < 1e-8:
                index = k
                break
        es = S[index, 2:4]

        if np.max(np.abs(bs - es)) > 1e-8:
            P.append(es)

            if np.max(np.abs(bp - es)) < 1e-8:
                return np.array(P)
            bs = es
        S = np.delete(S, index, axis=0)
    return np.array(P)


def ChangeVariable(A, b, k):
    y1 = np.zeros(3)
    xi = (A[k] * b[k]) / (A[k] @ A[k])

    l = np.argmin(np.abs(A[k]))
    l1 = ((l + 1) % 3)
    l2 = ((l1 + 1) % 3)

    y1[l1], y1[l2] = A[k, l2], -A[k, l1]
    y2 = np.cross(A[k], y1)

    index = np.array([l for l in range(len(A)) if l != k])
    A, b = A[index], b[index]

    At = np.array([A @ y1, A @ y2]).T
    bt = b - A @ xi

    return xi, At, bt, y1, y2


def _check_plain_system(A, b, ndim):
    if isinstance(A, INTERVAL_CLASSES) or isinstance(b, INTERVAL_CLASSES):
        raise Exception('Interval type system!')

    A = np.asarray(A)
    b = np.asarray(b)
    n, m = A.shape

    if ndim == 2:
        if m > 2:
            raise ValueError('There should be two columns in matrix A')
    else:
        if m != 3:
            raise ValueError('There should be three columns in matrix A')
    if b.shape[0] != n:
        raise ValueError(
            'The size of the matrix A must be consistent with the size of '
            'the vector of the right part of b'
        )
    return A, b


def lineqs_geometry(A, b, bounds=None, state: Optional[BoundState] = None):
    """Build the ordered vertices of a plain two-dimensional solution set."""

    A, b = _check_plain_system(A, b, 2)
    A, b, _ = clear_zero_rows(A, b)

    S = BoundaryIntervals(A, b)
    if len(S) == 0:
        return S

    PP, _, binf = ParticularPoints(S, A, b)

    if np.any(binf):
        if bounds is None:
            PP = np.array(PP)
            PPmin, PPmax = np.min(PP, axis=0), np.max(PP, axis=0)
            center = (PPmin + PPmax) / 2
            rm = max((PPmax - PPmin) / 2)

            if state is not None:
                state.remember(max(abs(center) + 5 * rm))

            A = np.append(np.append(A, np.eye(2)), -np.eye(2)).reshape(
                (len(A) + 4, 2))
            b = np.append(np.append(b, center - 5 * rm), -(center + 5 * rm))
        else:
            A = np.append(np.append(A, np.eye(2)), -np.eye(2)).reshape(
                (len(A) + 4, 2))
            b = np.append(
                np.append(b, [bounds[0][0], bounds[0][1]]),
                [-bounds[1][0], -bounds[1][1]],
            )

        S = BoundaryIntervals(A, b)

    return Intervals2Path(S)


def lineqs3d_geometry(A, b, bounds=None, state: Optional[BoundState] = None):
    """Build the polygons of a plain three-dimensional solution set."""

    A, b = _check_plain_system(A, b, 3)
    A, b, _ = clear_zero_rows(A, b, ndim=3)
    A, b = non_repeat(A, b)

    n, m = A.shape
    V = []
    PP = []
    cfinite = True

    for k in range(n):
        xi, At, bt, y1, y2 = ChangeVariable(A, b, k)
        At, bt, cnmtyt = clear_zero_rows(At, bt)

        if not cnmtyt:
            continue

        if len(bt) == 0:
            PP.append(xi)
            cfinite = False
            continue

        St = BoundaryIntervals(At, bt)
        if len(St) == 0:
            continue

        PPt, nV, binf = ParticularPoints(St, At, bt)

        PPtt = []
        for l in range(len(PPt)):
            PPtt.append((xi + y1 * PPt[l, 0]) + y2 * PPt[l, 1])

        PP.append(PPtt)

        if np.any(binf):
            cfinite = False
        if not nV:
            V.append(PPtt)

    if len(PP) == 0:
        return Lineqs3DGeometry([], n)

    if not cfinite:
        if bounds is None:
            x, y, z = [], [], []
            for pp in PP:
                for el in pp:
                    x.append(el[0])
                    y.append(el[1])
                    z.append(el[2])

            x = np.array(x)
            y = np.array(y)
            z = np.array(z)

            xmin, ymin, zmin = np.min(x), np.min(y), np.min(z)
            xmax, ymax, zmax = np.max(x), np.max(y), np.max(z)

            center = np.array([0, 0, 0]) + (x + y + z).mean()
            rm = (xmax - xmin) + (ymax - ymin) + (zmax - zmin)

            if rm <= 1e-14:
                rm = rm + 1

            if state is not None:
                state.remember(max(abs(center) + 1 * rm))

            A = np.append(np.append(A, np.eye(3)), -np.eye(3)).reshape(
                (len(A) + 6, 3))
            b = np.append(np.append(b, center - rm), -(center + rm))
        else:
            A = np.append(np.append(A, np.eye(3)), -np.eye(3)).reshape(
                (len(A) + 6, 3))
            b = np.append(
                np.append(b, [bounds[0][0], bounds[0][1], bounds[0][2]]),
                [-bounds[1][0], -bounds[1][1], -bounds[1][2]],
            )

    vertices = []
    mn = len(b)
    for i in range(mn):
        xi, At, bt, y1, y2 = ChangeVariable(A, b, i)
        At, bt, cnmtyt = clear_zero_rows(At, bt)

        if not cnmtyt:
            continue

        St = BoundaryIntervals(At, bt)
        if len(St) > 0:
            Pt = Intervals2Path(St)
            P = []
            for l in range(len(Pt)):
                P.append((xi + y1 * Pt[l, 0]) + y2 * Pt[l, 1])

            vertices.append(np.array(P))

    return Lineqs3DGeometry(vertices, n)


def _intlinincr2_algo(A, b, consistency, bounds, state):
    ortant = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    vertices = []
    n, m = A.shape

    if m > 2:
        raise ValueError('There should be two columns in matrix A')
    if b.shape[0] != n:
        raise ValueError(
            'The size of the matrix A must be consistent with the size of '
            'the vector of the right part of b'
        )

    for ort in range(4):
        tmp = A.copy()
        WorkListA = np.zeros((2 * n + m, m))
        WorkListb = np.zeros(2 * n + m)

        for k in range(m):
            if ortant[ort][k] == -1:
                tmp[:, k] = tmp[:, k].dual
            WorkListA[2 * n + k, k] = -ortant[ort][k]

        if consistency == 'uni':
            WorkListA[:n], WorkListA[n:2 * n] = tmp.a, -tmp.b
            WorkListb[:n], WorkListb[n:2 * n] = b.b, -b.a
        elif consistency == 'tol':
            WorkListA[:n], WorkListA[n:2 * n] = -tmp.a, tmp.b
            WorkListb[:n], WorkListb[n:2 * n] = -b.a, b.b
        else:
            msg = ('Неверно указан тип согласования системы! '
                   "Используйте 'uni' или 'tol'.")
            raise Exception(msg)

        raw = lineqs_geometry(
            -WorkListA, -WorkListb, bounds=bounds, state=state)
        vertices.append(raw if raw.size == 0 else unique(raw))

    return vertices


def intlinincr2_geometry(
        A, b, consistency='uni', bounds=None,
        state: Optional[BoundState] = None):
    """Build the four orthant vertex sets of an interval two-dimensional system."""

    active = state if state is not None else BoundState()
    vertices = _intlinincr2_algo(A, b, consistency, bounds, active)

    if active.radii:
        vertices = _intlinincr2_algo(
            A, b, consistency, active.bounds_2d(), active)

    active.clear()
    return vertices


def _intlinincr3_algo(A, b, consistency, bounds, state):
    ortant = [(1, 1, 1), (-1, 1, 1), (-1, -1, 1), (1, -1, 1),
              (1, 1, -1), (-1, 1, -1), (-1, -1, -1), (1, -1, -1)]
    vertices = []
    n, m = A.shape

    if m > 3:
        raise ValueError('There should be three columns in matrix A')
    if b.shape[0] != n:
        raise ValueError(
            'The size of the matrix A must be consistent with the size of '
            'the vector of the right part of b'
        )

    gxmin, gymin, gzmin = infinity, infinity, infinity
    gxmax, gymax, gzmax = -infinity, -infinity, -infinity

    for ort in range(8):
        tmp = A.copy()
        WorkListA = np.zeros((2 * n + m, m))
        WorkListb = np.zeros(2 * n + m)

        for k in range(m):
            if ortant[ort][k] == -1:
                tmp[:, k] = tmp[:, k].dual
            WorkListA[2 * n + k, k] = -ortant[ort][k]

        if consistency == 'uni':
            WorkListA[:n], WorkListA[n:2 * n] = tmp.a, -tmp.b
            WorkListb[:n], WorkListb[n:2 * n] = b.b, -b.a
        elif consistency == 'tol':
            WorkListA[:n], WorkListA[n:2 * n] = -tmp.a, tmp.b
            WorkListb[:n], WorkListb[n:2 * n] = -b.a, b.b
        else:
            msg = ('Неверно указан тип согласования системы! '
                   "Используйте 'uni' или 'tol'.")
            raise Exception(msg)

        for k in range(2 * n):
            if WorkListb[k] >= 0:
                WorkListb[k] -= 1e-15
            else:
                WorkListb[k] += 1e-15

        result = lineqs3d_geometry(
            -WorkListA, -WorkListb, bounds=bounds, state=state)
        vertices.append(result.vertices)

        for v in result.vertices:
            gxmin = min(gxmin, np.min(v[:, 0]))
            gymin = min(gymin, np.min(v[:, 1]))
            gzmin = min(gzmin, np.min(v[:, 2]))

            gxmax = max(gxmax, np.max(v[:, 0]))
            gymax = max(gymax, np.max(v[:, 1]))
            gzmax = max(gzmax, np.max(v[:, 2]))

    return vertices, (gxmin, gymin, gzmin, gxmax, gymax, gzmax)


def intlinincr3_geometry(
        A, b, consistency='uni', bounds=None,
        state: Optional[BoundState] = None) -> IntLinIncR3Geometry:
    """Build the eight orthant polygon sets of an interval 3D system."""

    active = state if state is not None else BoundState()
    vertices, extrema = _intlinincr3_algo(A, b, consistency, bounds, active)

    if active.radii:
        vertices, extrema = _intlinincr3_algo(
            A, b, consistency, active.bounds_3d(), active)

    active.clear()
    return IntLinIncR3Geometry(vertices, extrema)
