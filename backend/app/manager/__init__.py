"""LARS Manager — longitudinal logs + educational recommendation engine (v0)."""
from .engine import recommend, derive_features, Recommendation, RedFlag, DISCLAIMER
from . import models

__all__ = ["recommend", "derive_features", "Recommendation", "RedFlag",
           "DISCLAIMER", "models"]
