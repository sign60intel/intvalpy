"""Optional visualization layer for intvalpy.

This is the only package that imports matplotlib. Geometry and solvers live in
``intvalpy.kernel`` and ``intvalpy.linear`` and do not depend on plotting.
"""

from .ipplot import IPlot
from .plot2d import plot_intlinincr2, plot_lineqs
from .plot3d import plot_intlinincr3, plot_lineqs3d

__all__ = [
    "IPlot",
    "plot_lineqs",
    "plot_intlinincr2",
    "plot_lineqs3d",
    "plot_intlinincr3",
]
