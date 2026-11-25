"""Backward-compatible import location for :class:`IPlot`.

The implementation lives in :mod:`intvalpy.viz`. Prefer importing from there;
this module is kept only for existing imports.
"""

import warnings

from ..viz.ipplot import IPlot

warnings.warn(
    "intvalpy.kernel.visualization is deprecated; use intvalpy.viz.",
    DeprecationWarning,
    stacklevel=2,
)

__all__ = ["IPlot"]
