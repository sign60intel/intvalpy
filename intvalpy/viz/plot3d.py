"""Three-dimensional plotting of already computed solution-set geometry."""

import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


def plot_lineqs3d(
        vertices,
        *,
        n=None,
        color='C0',
        alpha=0.5,
        s=10,
        size=(8, 8),
        bounds=None
    ):
    """Draw the polygons of a plain three-dimensional solution set."""

    fig = plt.figure(figsize=size)
    ax = fig.add_subplot(111, projection='3d')

    if bounds is not None:
        ax.set_xlim((bounds[0][0], bounds[1][0]))
        ax.set_ylim((bounds[0][1], bounds[1][1]))
        ax.set_zlim((bounds[0][2], bounds[1][2]))

    l = 0
    for v in vertices:
        if n is not None and l >= n:
            color = 'red'

        x, y, z = v[:, 0], v[:, 1], v[:, 2]
        poly3d = [list(zip(x, y, z))]
        poly = Poly3DCollection(poly3d, linewidths=1)
        poly.set_alpha(alpha)
        poly.set_facecolor(color)
        ax.add_collection3d(poly)

        ax.plot(x, y, z, color='black', alpha=1)
        ax.scatter(x, y, z, s=s, color='black')
        l += 1

    return fig


def plot_intlinincr3(
        vertices,
        *,
        n,
        extrema,
        color='C0',
        alpha=0.5,
        s=10,
        size=(8, 8),
        bounds=None,
        zero_lvl=True
    ):
    """Draw the eight orthant polygon sets of an interval 3D system."""

    fig = plt.figure(figsize=size)
    ax = fig.add_subplot(111, projection='3d')

    if bounds is not None:
        ax.set_xlim((bounds[0][0], bounds[1][0]))
        ax.set_ylim((bounds[0][1], bounds[1][1]))
        ax.set_zlim((bounds[0][2], bounds[1][2]))

    gxmin, gymin, gzmin, gxmax, gymax, gzmax = extrema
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
            poly = Poly3DCollection(poly3d, linewidths=1)
            poly.set_alpha(alpha)
            poly.set_facecolor(color)
            ax.add_collection3d(poly)

            ax.plot(x, y, z, color='black', alpha=1)
            ax.scatter(x, y, z, s=s, color='black')
            l += 1

    return fig
