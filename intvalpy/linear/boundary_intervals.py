import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from ..kernel.preprocessing import unique
from ..kernel.real_intervals import INTERVAL_CLASSES
from .geometry import (
    BoundaryIntervals,
    BoundState,
    ChangeVariable,
    IntLinIncR3Geometry,
    Intervals2Path,
    ParticularPoints,
    intlinincr2_geometry,
    intlinincr3_geometry,
    lineqs_geometry,
    lineqs3d_geometry,
)


# Legacy clipping accumulator. Geometry builders receive it explicitly so that
# the old cross-call behaviour is preserved without hidden state in geometry.py.
__center_rm = BoundState()


def lineqs(
        A,
        b,
        show=True,
        title="Solution Set",
        color='gray',
        bounds=None,
        alpha=0.5,
        s=10,
        size=(15, 15),
        save=False
    ):
    """
    The function visualizes the set of solutions of a system of linear algebraic
    inequalities A x >= b with two variables by the method of boundary intervals, and
    also outputs the vertices of the set of solutions.

    If the set of solutions is unlimited, then the algorithm independently
    selects the rendering boundaries.

    Parameters:

            A: float, array_like
                Matrix of a system of linear algebraic inequalities.

            b: float, array_like
                The vector of the right part of the system of linear algebraic inequalities.

            show: bool, optional
                This parameter is responsible for whether a set of solutions will be shown.
                By default, the value is set to True, i.e. the graph is being drawn.

            title: str, optional
                The top legend of the graph.

            color: str, optional
                The color of the inner area of the set of solutions.

            bounds: array_like, optional
                Borders of the drawing area. The first element of the array is responsible
                for the lower faces on the OX and OY axes, and the second for the upper ones.
                Thus, in order to OX lay within [-2, 2], and OY within [-3, 4],
                it is necessary to set bounds as [[-2, -3], [2, 4]].

            alpha: float, optional
                Transparency of the graph.

            s: float, optional
                How big are the points of the vertices.

            size: tuple, optional
                The size of the drawing window.

            save: bool, optional
                If the value is True, the graph is saved.

    Returns:

            out: list
                Returns a list of ordered vertices.
                If show = True, then the graph is drawn.
    """

    vertices = lineqs_geometry(A, b, bounds=bounds, state=__center_rm)

    if vertices.size == 0:
        return vertices

    if show:
        fig = plt.figure(figsize=size)
        ax = fig.add_subplot(111, title=title)

        x, y = vertices[:, 0], vertices[:, 1]
        ax.fill(x, y, linestyle='-', linewidth=1, color=color, alpha=alpha)
        ax.scatter(x, y, s=s, color='black', alpha=1)

        if save:
            fig.savefig(title + ".png")

    return unique(vertices)


def IntLinIncR2(
        A,
        b,
        show=True,
        title="Solution Set",
        consistency='uni',
        bounds=None,
        color='gray',
        alpha=0.5,
        s=10,
        size=(15, 15),
        save=False
    ):
    """
    The function visualizes a set of solutions of an interval system of linear
    algebraic equations A x = b with two variables by the boundary value method
    intervals, and also outputs the vertices of the set of solutions.

    If the set of solutions is unlimited, then the algorithm independently
    selects the rendering boundaries.

    Parameters:

            A: Interval
                The input interval matrix of ISLAE, which can be either square or rectangular.

            b: Interval
                The interval vector of the right part of the ISLAE.

            show: bool, optional
                This parameter is responsible for whether a set of solutions will be shown.
                By default, the value is set to True, i.e. the graph is being drawn.

            title: str, optional
                The top legend of the graph.

            consistency: str, optional
                A parameter for selecting the type of a set of solutions.
                If consistency = "uni", then the function returns the united set of the solution.
                If consistency = "tol", then the tolerance set of the solution.

            bounds: array_like, optional
                Borders of the drawing area. The first element of the array is responsible
                for the lower faces on the OX and OY axes, and the second for the upper ones.
                Thus, in order to OX lay within [-2, 2], and OY within [-3, 4],
                it is necessary to set bounds as [[-2, -3], [2, 4]].

            color: str, optional
                The color of the inner area of the set of solutions.

            alpha: float, optional
                Transparency of the graph.

            s: float, optional
                How big are the points of the vertices.

            size: tuple, optional
                The size of the drawing window.

            save: bool, optional
                If the value is True, the graph is saved.

    Returns:

            out: list
                Returns a list of ordered vertices in each ortant starting from the first
                and making a detour in a positive direction. If show = True, then the
                graph is drawn.
    """

    if not (isinstance(A, INTERVAL_CLASSES) or isinstance(b, INTERVAL_CLASSES)):
        return lineqs(A, b, show=show, title=title, color=color, bounds=bounds,
                      alpha=alpha, s=s, size=size, save=save)

    vertices = intlinincr2_geometry(
        A, b, consistency=consistency, bounds=bounds, state=__center_rm)

    if show:
        fig = plt.figure(figsize=size)
        ax = fig.add_subplot(111, title=title)

        for k in range(4):
            if len(vertices[k]) > 0:
                x, y = vertices[k][:, 0], vertices[k][:, 1]
                ax.fill(x, y, linestyle='-', linewidth=1, color=color, alpha=alpha)
                ax.scatter(x, y, s=s, color='black', alpha=1)
        if save:
            fig.savefig(title + ".png")

    return vertices


def lineqs3D(
        A,
        b,
        show=True,
        color='C0',
        alpha=0.5,
        s=10,
        size=(8, 8),
        bounds=None
    ):
    """
    The function visualizes the set of solutions of a system of linear algebraic
    inequalities A x >= b with three variables by the method of boundary intervals, and
    also outputs the vertices of the set of solutions.

    If the set of solutions is unlimited, then the algorithm independently
    selects the rendering boundaries.

    Parameters:

        A: float, array_like
            Matrix of a system of linear algebraic inequalities.

        b: float, array_like
            The vector of the right part of the system of linear algebraic inequalities.

        show: bool, optional
            This parameter is responsible for whether a set of solutions will be shown.
            By default, the value is set to True, i.e. the graph is being drawn.

        color: str, optional
            The color of the inner area of the set of solutions.

        bounds: array_like, optional
            Borders of the drawing area. The first element of the array is responsible
            for the lower faces along the axes OX, OY and OZ, and the second for the upper ones.
            Thus, in order for OX to lie within [-2, 2], OY within [-3, 4], and OZ within [1, 5],
            it is necessary to set bounds as [[-2, -3, 1], [2, 4, 5]].

        alpha: float, optional
            Transparency of the graph.

        s: float, optional
            How big are the points of the vertices.

        size: tuple, optional
            The size of the drawing window.

    Returns:

        out: list
            Returns a list of ordered vertices.
            If show = True, then the graph is drawn.
    """

    result = lineqs3d_geometry(A, b, bounds=bounds, state=__center_rm)
    vertices = result.vertices

    if show:
        fig = plt.figure(figsize=size)
        ax = fig.add_subplot(111, projection='3d')

        if not (bounds is None):
            ax.set_xlim((bounds[0][0], bounds[1][0]))
            ax.set_ylim((bounds[0][1], bounds[1][1]))
            ax.set_zlim((bounds[0][2], bounds[1][2]))

        l = 0
        for v in vertices:
            if l >= result.n:
                color = 'red'

            x, y, z = v[:, 0], v[:, 1], v[:, 2]

            poly3d = [list(zip(x, y, z))]
            PC = Poly3DCollection(poly3d, linewidths=1)
            PC.set_alpha(alpha)
            PC.set_facecolor(color)
            ax.add_collection3d(PC)

            ax.plot(x, y, z, color='black', alpha=1)
            ax.scatter(x, y, z, s=s, color='black')
            l += 1

    return vertices


def IntLinIncR3(
        A,
        b,
        show=True,
        consistency='uni',
        color='C0',
        alpha=0.5,
        s=10,
        size=(8, 8),
        bounds=None,
        zero_lvl=True
    ):
    """
    The function visualizes a set of solutions of an interval system of linear
    algebraic equations A x = b with three variables by the boundary value method
    intervals, and also outputs the vertices of the set of solutions.

    If the set of solutions is unlimited, then the algorithm independently
    selects the rendering boundaries.

    Parameters:

        A: Interval
            The input interval matrix of ISLAE, which can be either square or rectangular.

        b: Interval
            The interval vector of the right part of the ISLAE.

        show: bool, optional
            This parameter is responsible for whether a set of solutions will be shown.
            By default, the value is set to True, i.e. the graph is being drawn.

        consistency: str, optional
            A parameter for selecting the type of a set of solutions.
            If consistency = "uni", then the function returns the united set of the solution.
            If consistency = "tol", then the tolerance set of the solution.

        bounds: array_like, optional
            Borders of the drawing area. The first element of the array is responsible
            for the lower faces along the axes OX, OY and OZ, and the second for the upper ones.
            Thus, in order for OX to lie within [-2, 2], OY within [-3, 4], and OZ within [1, 5],
            it is necessary to set bounds as [[-2, -3, 1], [2, 4, 5]].

        color: str, optional
            The color of the inner area of the set of solutions.

        alpha: float, optional
            Transparency of the graph.

        s: float, optional
            How big are the points of the vertices.

        size: tuple, optional
            The size of the drawing window.

    Returns:

        out: list
            Returns a list of ordered vertices in each ortant starting from the first
            and making a detour in a positive direction. If show = True, then the graph is drawn.
    """

    if not (isinstance(A, INTERVAL_CLASSES) or isinstance(b, INTERVAL_CLASSES)):
        return lineqs3D(A, b, show=False, color=color,
                        alpha=alpha, s=s, size=size, bounds=bounds)

    n, _ = A.shape
    result: IntLinIncR3Geometry = intlinincr3_geometry(
        A, b, consistency=consistency, bounds=bounds, state=__center_rm)
    vertices = result.vertices
    gxmin, gymin, gzmin, gxmax, gymax, gzmax = result.extrema

    if show:
        fig = plt.figure(figsize=size)
        ax = fig.add_subplot(111, projection='3d')

        if not bounds is None:
            ax.set_xlim((bounds[0][0], bounds[1][0]))
            ax.set_ylim((bounds[0][1], bounds[1][1]))
            ax.set_zlim((bounds[0][2], bounds[1][2]))

        color1 = color
        for el in vertices:
            color = color1
            l = 0
            for v in el:
                x, y, z = v[:, 0], v[:, 1], v[:, 2]
                xmin, ymin, zmin = np.min(abs(x)), np.min(abs(y)), np.min(abs(z))
                xmax, ymax, zmax = np.max(abs(x)), np.max(abs(y)), np.max(abs(z))

                if n <= l and l < n + 3 and (xmin * ymin * zmin == 0):
                    l += 1
                    continue

                elif zero_lvl and ((xmax == xmin and xmax == 0 and
                                    abs(gxmin * gxmax) > 1e-14) or
                                   (ymax == ymin and ymax == 0 and
                                    abs(gymin * gymax) > 1e-14) or
                                   (zmax == zmin and zmax == 0 and
                                    abs(gzmin * gzmax) > 1e-14)):
                    continue

                elif l >= n:
                    color = 'red'

                poly3d = [list(zip(x, y, z))]
                PC = Poly3DCollection(poly3d, linewidths=1)
                PC.set_alpha(alpha)
                PC.set_facecolor(color)
                ax.add_collection3d(PC)

                ax.plot(x, y, z, color='black', alpha=1)
                ax.scatter(x, y, z, s=s, color='black')
                l += 1

    return vertices
