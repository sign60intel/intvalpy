import warnings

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


def _viz_plotter(name):
    """Import a plotting function only when it is actually needed."""
    try:
        from .. import viz
    except ImportError as exc:
        raise ImportError(
            "Plotting requires the 'viz' extra: pip install intvalpy[viz]"
        ) from exc
    return getattr(viz, name)


def _legacy_plotter(name, old_name):
    """Return a plotter and warn about the deprecated plotting entry point."""
    warnings.warn(
        f"{old_name}(show=True) is deprecated; use intvalpy.viz.{name}.",
        DeprecationWarning,
        stacklevel=3,
    )
    return _viz_plotter(name)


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
        _legacy_plotter("plot_lineqs", "lineqs")(
            vertices,
            title=title,
            color=color,
            alpha=alpha,
            s=s,
            size=size,
            save=save,
        )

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
        _legacy_plotter("plot_intlinincr2", "IntLinIncR2")(
            vertices,
            title=title,
            color=color,
            alpha=alpha,
            s=s,
            size=size,
            save=save,
        )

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
        _legacy_plotter("plot_lineqs3d", "lineqs3D")(
            vertices,
            n=result.n,
            color=color,
            alpha=alpha,
            s=s,
            size=size,
            bounds=bounds,
        )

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

    if show:
        _legacy_plotter("plot_intlinincr3", "IntLinIncR3")(
            result.vertices,
            n=n,
            extrema=result.extrema,
            color=color,
            alpha=alpha,
            s=s,
            size=size,
            bounds=bounds,
            zero_lvl=zero_lvl,
        )

    return result.vertices
