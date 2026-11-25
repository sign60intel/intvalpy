import warnings

from .kernel import *
from .interval_estimation import *
from .linear import *
from .nonlinear import *
from .models import *
from ._version import __version__


def __getattr__(name):
    if name == "IPlot":
        warnings.warn(
            "intvalpy.IPlot is deprecated; use intvalpy.viz.IPlot.",
            DeprecationWarning,
            stacklevel=2,
        )
        from .viz import IPlot
        return IPlot
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted(set(globals()) | {"IPlot"})
