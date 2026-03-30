"""Legacy anomaly-detection reference package.

This package predates the generator-based `iotforge add anomaly` flow.
It remains importable for compatibility, but new projects should use the
generated `backend/anomaly/` app emitted by the add command.
"""

from .apps import AnomaliesConfig

__all__ = ["AnomaliesConfig"]
