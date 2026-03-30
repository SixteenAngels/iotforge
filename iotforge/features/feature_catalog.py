"""Shared catalog for generated feature routes and removable artifacts."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class FeatureSpec:
    name: str
    page_name: str | None = None
    route_path: str | None = None
    nav_label: str | None = None
    nav_icon: str | None = None
    backend_app: str | None = None
    backend_route: str | None = None
    backend_include: str | None = None
    extra_paths: tuple[str, ...] = field(default_factory=tuple)

    @property
    def import_line(self) -> str | None:
        if not self.page_name:
            return None
        return f'import {self.page_name} from "./pages/{self.page_name}";'

    @property
    def route_line(self) -> str | None:
        if not self.page_name or not self.route_path:
            return None
        return f'        <Route path="{self.route_path}" element={{<{self.page_name} />}} />'

    @property
    def nav_line(self) -> str | None:
        if not self.route_path or not self.nav_label or not self.nav_icon:
            return None
        return f'    {{ to: "{self.route_path}", label: "{self.nav_label}", icon: {self.nav_icon} }},'


FEATURE_SPECS = {
    "anomaly": FeatureSpec("anomaly", "Anomalies", "/anomalies", "Anomalies", "Activity", "anomaly", "api/anomaly/", "anomaly.urls", ("backend/anomaly", "frontend/src/pages/Anomalies.jsx")),
    "fleet": FeatureSpec("fleet", "Fleet", "/fleet", "Fleet", "Boxes", "fleet", "api/fleet/", "fleet.urls", ("backend/fleet", "frontend/src/pages/Fleet.jsx")),
    "shadow": FeatureSpec("shadow", "Shadow", "/shadow", "Shadow", "CloudCog", "shadow", "api/shadow/", "shadow.urls", ("backend/shadow", "frontend/src/pages/Shadow.jsx")),
    "export": FeatureSpec("export", "ExportPage", "/export", "Export", "Download", "export", "api/export/", "export.urls", ("backend/export", "frontend/src/pages/ExportPage.jsx")),
    "rbac": FeatureSpec("rbac", "RBAC", "/rbac", "RBAC", "Shield", "rbac", "api/rbac/", "rbac.urls", ("backend/rbac", "frontend/src/pages/RBAC.jsx")),
    "rules": FeatureSpec("rules", "Rules", "/rules", "Rules", "Workflow", "rules", "api/rules/", "rules.urls", ("backend/rules", "frontend/src/pages/Rules.jsx")),
    "scheduler": FeatureSpec("scheduler", "Scheduler", "/scheduler", "Scheduler", "Clock3", "scheduler", "api/scheduler/", "scheduler.urls", ("backend/scheduler", "frontend/src/pages/Scheduler.jsx")),
    "notifications": FeatureSpec("notifications", "Notifications", "/notifications", "Notifications", "Bell", "notifications", "api/notifications/", "notifications.urls", ("backend/notifications", "frontend/src/pages/Notifications.jsx")),
    "maps": FeatureSpec("maps", "Maps", "/maps", "Maps", "Map", "maps", "api/maps/", "maps.urls", ("backend/maps", "frontend/src/pages/Maps.jsx")),
    "webhooks": FeatureSpec("webhooks", "Webhooks", "/webhooks", "Webhooks", "Webhook", "webhooks", "api/webhooks/", "webhooks.urls", ("backend/webhooks", "frontend/src/pages/Webhooks.jsx")),
    "audit": FeatureSpec("audit", "Audit", "/audit", "Audit", "FileText", "audit", "api/audit/", "audit.urls", ("backend/audit", "frontend/src/pages/Audit.jsx")),
    "maintenance": FeatureSpec("maintenance", "Maintenance", "/maintenance", "Maintenance", "Wrench", "maintenance", "api/maintenance/", "maintenance.urls", ("backend/maintenance", "frontend/src/pages/Maintenance.jsx")),
    "multi-tenant": FeatureSpec("multi-tenant", "MultiTenant", "/multi-tenant", "Multi-Tenant", "Building2", "multitenant", "api/multitenant/", "multitenant.urls", ("backend/multitenant", "frontend/src/pages/MultiTenant.jsx")),
    "device-auth": FeatureSpec("device-auth", "DeviceAuth", "/device-auth", "Device Auth", "KeyRound", "deviceauth", "api/device-auth/", "deviceauth.urls", ("backend/deviceauth", "frontend/src/pages/DeviceAuth.jsx")),
    "energy": FeatureSpec("energy", "Energy", "/energy", "Energy", "Gauge", "energy", "api/energy/", "energy.urls", ("backend/energy", "frontend/src/pages/Energy.jsx")),
    "backups": FeatureSpec("backups", "Backups", "/backups", "Backups", "Archive", "backups", "api/backups/", "backups.urls", ("backend/backups", "frontend/src/pages/Backups.jsx")),
    "observability": FeatureSpec("observability", "Observability", "/observability", "Observability", "Activity", "observability", "api/observability/", "observability.urls", ("backend/observability", "frontend/src/pages/Observability.jsx")),
    "camera": FeatureSpec("camera", "Camera", "/camera", "Camera", "Camera", "camera", "api/camera/", "camera.urls", ("backend/camera", "frontend/src/pages/Camera.jsx")),
    "billing": FeatureSpec("billing", "Billing", "/billing", "Billing", "CreditCard", "billing", "api/billing/", "billing.urls", ("backend/billing", "frontend/src/pages/Billing.jsx")),
    "sso": FeatureSpec("sso", "SSO", "/sso", "SSO", "LockKeyhole", "sso", "api/sso/", "sso.urls", ("backend/sso", "frontend/src/pages/SSO.jsx")),
    "forecasting": FeatureSpec("forecasting", "Forecasting", "/forecasting", "Forecasting", "TrendingUp", "forecasting", "api/forecasting/", "forecasting.urls", ("backend/forecasting", "frontend/src/pages/Forecasting.jsx")),
    "provisioning": FeatureSpec("provisioning", "Provisioning", "/provisioning", "Provisioning", "Cpu", "provisioning", "api/provisioning/", "provisioning.urls", ("backend/provisioning", "frontend/src/pages/Provisioning.jsx")),
    "secrets": FeatureSpec("secrets", "Secrets", "/secrets", "Secrets", "KeyRound", "secretsmgr", "api/secrets/", "secretsmgr.urls", ("backend/secretsmgr", "frontend/src/pages/Secrets.jsx")),
    "classifier": FeatureSpec("classifier", "Classifier", "/classifier", "Classifier", "Cpu", "classifier", "api/classifier/", "classifier.urls", ("backend/classifier", "frontend/src/pages/Classifier.jsx")),
    "rootcause": FeatureSpec("rootcause", "RootCause", "/rootcause", "Root Cause", "Activity", "rootcause", "api/rootcause/", "rootcause.urls", ("backend/rootcause", "frontend/src/pages/RootCause.jsx")),
    "digitaltwin": FeatureSpec("digitaltwin", "DigitalTwin", "/digitaltwin", "Digital Twin", "Workflow", "digitaltwin", "api/digitaltwin/", "digitaltwin.urls", ("backend/digitaltwin", "frontend/src/pages/DigitalTwin.jsx")),
    "timeseries": FeatureSpec("timeseries", "Timeseries", "/timeseries", "Timeseries", "Activity", "timeseries", "api/timeseries/", "timeseries.urls", ("backend/timeseries", "frontend/src/pages/Timeseries.jsx")),
    "notebooks": FeatureSpec("notebooks", "Notebooks", "/notebooks", "Notebooks", "FileText", "notebooks", "api/notebooks/", "notebooks.urls", ("backend/notebooks", "frontend/src/pages/Notebooks.jsx")),
    "hardening": FeatureSpec("hardening", "Hardening", "/hardening", "Hardening", "Shield", "hardening", "api/hardening/", "hardening.urls", ("backend/hardening", "frontend/src/pages/Hardening.jsx")),
    "mobile": FeatureSpec("mobile", extra_paths=("mobile",)),
    "storybook": FeatureSpec("storybook", extra_paths=(".storybook", "frontend/src/stories")),
    "k8s": FeatureSpec("k8s", extra_paths=("deploy/k8s",)),
    "seed": FeatureSpec("seed", "SeedData", "/seed", "Seed", "Database", "seeddata", "api/seed/", "seeddata.urls", ("backend/seeddata", "frontend/src/pages/SeedData.jsx", "demo/seed-data.json")),
    "marketplace": FeatureSpec("marketplace", "Marketplace", "/marketplace", "Marketplace", "Puzzle", None, None, None, ("plugins/marketplace.json", "frontend/src/pages/Marketplace.jsx")),
}


FEATURE_ORDER = tuple(FEATURE_SPECS.keys())
