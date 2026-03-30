"""Advanced feature generators dispatcher — coordinates all feature modules.

This module provides the unified interface for generating advanced IoT features.
Individual feature generators have been split into focused modules by category:
  - advanced_data: anomaly, fleet, shadow, export, energy
  - advanced_ops: rules, scheduler, notifications, maintenance, audit, observability, backups
  - advanced_security: rbac, device_auth, sso, secrets, hardening
  - advanced_integrations: webhooks, maps, camera, billing, forecasting, provisioning
  - advanced_intelligence: classifier, rootcause, digitaltwin, timeseries, notebooks
  - advanced_admin: multitenant, admin_dashboard
  - advanced_extras: k8s, marketplace, mobile, seed, storybook, catalog

All functions are re-exported here for backward compatibility and discoverability.
"""

from __future__ import annotations
from pathlib import Path

# Import patch utilities for generator functions
from ._patch import ensure_django_app, ensure_django_url, ensure_react_app_route, ensure_react_nav_item, ensure_react_page, ensure_requirements

# Data & Measurement Features
from .advanced_data import (
    generate_anomaly,
    generate_fleet,
    generate_shadow,
    generate_export,
    generate_energy,
)

# Operations & Automation Features
from .advanced_ops import (
    generate_rules,
    generate_scheduler,
    generate_notifications,
    generate_maintenance,
    generate_audit,
    generate_observability,
    generate_backups,
)

# Security & Access Control Features
from .advanced_security import (
    generate_rbac,
    generate_device_auth,
    generate_sso,
    generate_secrets,
    generate_hardening,
)

# Integration & External Services Features
from .advanced_integrations import (
    generate_webhooks,
    generate_maps,
    generate_camera,
    generate_billing,
    generate_forecasting,
    generate_provisioning,
)

# Intelligence & Analytics Features
from .advanced_intelligence import (
    generate_classifier,
    generate_rootcause,
    generate_digitaltwin,
    generate_timeseries,
    generate_notebooks,
)

# Admin & Platform Features
from .advanced_admin import (
    generate_multitenant,
    generate_admin_dashboard,
)

# Extra & Extended Features
from .advanced_extras import (
    generate_k8s,
    generate_marketplace,
    generate_mobile,
    generate_seed,
    generate_storybook,
    patch_react_navigation,
)

# Utilities & Testing Features
from .advanced_utils import (
    generate_docs,
    generate_e2e,
    generate_lora,
)

# Re-export all generators for use by CLI and direct imports
__all__ = [
    # Data features (5)
    "generate_anomaly",
    "generate_fleet",
    "generate_shadow",
    "generate_export",
    "generate_energy",
    # Operations features (7)
    "generate_rules",
    "generate_scheduler",
    "generate_notifications",
    "generate_maintenance",
    "generate_audit",
    "generate_observability",
    "generate_backups",
    # Security features (5)
    "generate_rbac",
    "generate_device_auth",
    "generate_sso",
    "generate_secrets",
    "generate_hardening",
    # Integration features (6)
    "generate_webhooks",
    "generate_maps",
    "generate_camera",
    "generate_billing",
    "generate_forecasting",
    "generate_provisioning",
    # Intelligence features (5)
    "generate_classifier",
    "generate_rootcause",
    "generate_digitaltwin",
    "generate_timeseries",
    "generate_notebooks",
    # Admin features (2)
    "generate_multitenant",
    "generate_admin_dashboard",
    # Extras (6)
    "generate_k8s",
    "generate_marketplace",
    "generate_mobile",
    "generate_seed",
    "generate_storybook",
    "patch_react_navigation",
    # Utilities & Testing (3)
    "generate_docs",
    "generate_e2e",
    "generate_lora",
]
