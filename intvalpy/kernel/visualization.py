"""Backward-compatible import location for :class:`IPlot`.

The implementation now lives in :mod:`intvalpy.viz`. This shim keeps
``intvalpy.kernel.IPlot`` working until the top-level lazy proxy is introduced.
"""

from ..viz.ipplot import IPlot

__all__ = ["IPlot"]
