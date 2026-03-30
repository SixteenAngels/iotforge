"""Advanced feature generators dispatcher — coordinates all feature modules.

This module provides the unified interface for generating advanced IoT features.
Individual feature generators have been split into focused modules by category:
  - advanced_data: anomaly, fleet, shadow, export, energy
  - advanced_security: rbac, device_auth, sso, secrets, hardening  
  - advanced_ops: rules, scheduler, notifications, maintenance, audit, observability, backups
  - advanced_integrations: webhooks, maps, camera, billing, forecasting
  - advanced_intelligence: classifier, rootcause, digitaltwin, timeseries, notebooks
  - advanced_admin: multitenant, provisioning

All functions are re-exported here for backward compatibility.
"""

from __future__ import annotations
from pathlib import Path

# Import all feature generators from split modules
from .advanced_data import (
    generate_anomaly,
    generate_fleet,
    generate_shadow,
    generate_export,
    generate_energy,
)

from .advanced_extras import (
    generate_k8s,
    generate_marketplace,
    generate_mobile,
    generate_seed,
    generate_storybook,
    patch_catalog_navigation,
)

# Re-export all generators for use by CLI
__all__ = [
    # Data features
    "generate_anomaly",
    "generate_fleet",
    "generate_shadow",
    "generate_export",
    "generate_energy",
    # Extras
    "generate_k8s",
    "generate_marketplace",
    "generate_mobile",
    "generate_seed",
    "generate_storybook",
    "patch_catalog_navigation",
]
