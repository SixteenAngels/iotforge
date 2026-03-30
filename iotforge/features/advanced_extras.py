"""Extra advanced scaffolds and shared feature operations."""

from __future__ import annotations

import shutil
from pathlib import Path

from ._patch import (
    ensure_django_app,
    ensure_django_url,
    ensure_react_app_route,
    ensure_react_nav_item,
    ensure_react_page,
    remove_django_app,
    remove_django_url,
    remove_react_app_route,
    remove_react_nav_item,
)
from .feature_catalog import FEATURE_ORDER, FEATURE_SPECS


def patch_catalog_navigation(project_dir: Path, features: tuple[str, ...] | None = None) -> None:
    names = features or FEATURE_ORDER
    for name in names:
        spec = FEATURE_SPECS.get(name)
        if not spec:
            continue
        if spec.page_name:
            page_path = project_dir / "frontend" / "src" / "pages" / f"{spec.page_name}.jsx"
            if not page_path.exists():
                continue
        if spec.import_line and spec.route_line:
            ensure_react_app_route(project_dir, spec.import_line, spec.route_line)
        if spec.nav_line:
            ensure_react_nav_item(project_dir, spec.nav_line)


def remove_feature_scaffold(project_dir: Path, feature: str) -> None:
    spec = FEATURE_SPECS.get(feature)
    if not spec:
        return
    if spec.import_line and spec.route_line:
        remove_react_app_route(project_dir, spec.import_line, spec.route_line)
    if spec.nav_line:
        remove_react_nav_item(project_dir, spec.nav_line)
    if spec.backend_app and spec.backend_route and spec.backend_include:
        remove_django_app(project_dir, spec.backend_app)
        remove_django_url(project_dir, spec.backend_route, spec.backend_include)
    for rel in spec.extra_paths:
        target = project_dir / rel
        if target.is_dir():
            shutil.rmtree(target, ignore_errors=True)
        elif target.exists():
            target.unlink()


def generate_mobile(project_dir: Path) -> None:
    mobile_dir = project_dir / "mobile"
    screens_dir = mobile_dir / "src" / "screens"
    screens_dir.mkdir(parents=True, exist_ok=True)
    (mobile_dir / "package.json").write_text(
        '{\n'
        '  "name": "iotforge-mobile",\n'
        '  "private": true,\n'
        '  "scripts": {\n'
        '    "start": "expo start",\n'
        '    "android": "expo run:android",\n'
        '    "ios": "expo run:ios"\n'
        '  },\n'
        '  "dependencies": {\n'
        '    "expo": "^53.0.0",\n'
        '    "react": "^19.0.0",\n'
        '    "react-native": "^0.79.0"\n'
        '  }\n'
        '}\n',
        encoding="utf-8",
    )
    (mobile_dir / "app.json").write_text('{"expo":{"name":"iotforge Mobile","slug":"iotforge-mobile"}}\n', encoding="utf-8")
    (mobile_dir / "App.js").write_text(
        'import { SafeAreaView, ScrollView, Text, View } from "react-native";\n'
        'export default function App(){return <SafeAreaView style={{flex:1,backgroundColor:"#08111a"}}><ScrollView contentContainerStyle={{padding:24,gap:16}}><Text style={{color:"#f8fafc",fontSize:28,fontWeight:"700"}}>iotforge Mobile</Text><View style={{backgroundColor:"#0f172a",padding:16,borderRadius:16}}><Text style={{color:"#94a3b8"}}>Companion app scaffold for device status, alerts, and quick actions.</Text></View></ScrollView></SafeAreaView>;}\n',
        encoding="utf-8",
    )
    (screens_dir / "DashboardScreen.js").write_text(
        'export default function DashboardScreen(){ return null; }\n',
        encoding="utf-8",
    )


def generate_storybook(project_dir: Path) -> None:
    storybook_dir = project_dir / ".storybook"
    stories_dir = project_dir / "frontend" / "src" / "stories"
    storybook_dir.mkdir(parents=True, exist_ok=True)
    stories_dir.mkdir(parents=True, exist_ok=True)
    (storybook_dir / "main.js").write_text(
        'export default {\n'
        '  stories: ["../frontend/src/**/*.stories.@(js|jsx)"],\n'
        '  addons: ["@storybook/addon-essentials"],\n'
        '  framework: { name: "@storybook/react-vite", options: {} },\n'
        '};\n',
        encoding="utf-8",
    )
    (storybook_dir / "preview.js").write_text('export const parameters = { layout: "fullscreen" };\n', encoding="utf-8")
    (stories_dir / "Dashboard.stories.jsx").write_text(
        'export default { title: "Pages/Dashboard" };\n'
        'export const EmptyState = () => <div style={{padding:24,color:"#e2e8f0",background:"#0f172a"}}>Dashboard story scaffold</div>;\n',
        encoding="utf-8",
    )


def generate_k8s(project_dir: Path, backend: str) -> None:
    k8s_dir = project_dir / "deploy" / "k8s"
    k8s_dir.mkdir(parents=True, exist_ok=True)
    backend_port = 8000 if backend in {"django", "fastapi"} else 3001
    (k8s_dir / "deployment.yaml").write_text(
        f'apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: iotforge-backend\nspec:\n  replicas: 1\n  selector:\n    matchLabels:\n      app: iotforge-backend\n  template:\n    metadata:\n      labels:\n        app: iotforge-backend\n    spec:\n      containers:\n        - name: backend\n          image: iotforge/backend:latest\n          ports:\n            - containerPort: {backend_port}\n',
        encoding="utf-8",
    )
    (k8s_dir / "service.yaml").write_text(
        f'apiVersion: v1\nkind: Service\nmetadata:\n  name: iotforge-backend\nspec:\n  selector:\n    app: iotforge-backend\n  ports:\n    - port: 80\n      targetPort: {backend_port}\n',
        encoding="utf-8",
    )
    (k8s_dir / "ingress.yaml").write_text(
        'apiVersion: networking.k8s.io/v1\nkind: Ingress\nmetadata:\n  name: iotforge\nspec:\n  rules:\n    - host: iotforge.local\n      http:\n        paths:\n          - path: /\n            pathType: Prefix\n            backend:\n              service:\n                name: iotforge-backend\n                port:\n                  number: 80\n',
        encoding="utf-8",
    )


def generate_seed(project_dir: Path, backend: str) -> None:
    demo_dir = project_dir / "demo"
    demo_dir.mkdir(parents=True, exist_ok=True)
    (demo_dir / "seed-data.json").write_text(
        '{\n'
        '  "devices": [{"device_id":"demo-001","name":"Boiler Room Sensor"}],\n'
        '  "readings": [{"device_id":"demo-001","payload":{"temperature":24.8,"humidity":54.1}}],\n'
        '  "anomalies": [{"device_id":"demo-001","field":"temperature","severity":"medium"}]\n'
        '}\n',
        encoding="utf-8",
    )
    if backend == "django":
        app_dir = project_dir / "backend" / "seeddata"
        (app_dir / "management" / "commands").mkdir(parents=True, exist_ok=True)
        (app_dir / "__init__.py").write_text("", encoding="utf-8")
        (app_dir / "apps.py").write_text(
            'from django.apps import AppConfig\n\nclass SeeddataConfig(AppConfig):\n    default_auto_field="django.db.models.BigAutoField"\n    name="seeddata"\n',
            encoding="utf-8",
        )
        (app_dir / "urls.py").write_text(
            'from django.http import JsonResponse\nfrom django.urls import path\n\n'
            'def manifest(_request):\n    return JsonResponse({"seed":"demo/seed-data.json"})\n\n'
            'urlpatterns=[path("manifest/", manifest)]\n',
            encoding="utf-8",
        )
        (app_dir / "management" / "__init__.py").write_text("", encoding="utf-8")
        (app_dir / "management" / "commands" / "__init__.py").write_text("", encoding="utf-8")
        (app_dir / "management" / "commands" / "seed_demo.py").write_text(
            'from django.core.management.base import BaseCommand\n\n'
            'class Command(BaseCommand):\n'
            '    help="Load demo seed data references for generated projects."\n\n'
            '    def handle(self, *args, **kwargs):\n'
            '        self.stdout.write(self.style.SUCCESS("Demo seed manifest available at demo/seed-data.json"))\n',
            encoding="utf-8",
        )
        ensure_django_app(project_dir, "seeddata")
        ensure_django_url(project_dir, "api/seed/", "seeddata.urls")
    ensure_react_page(
        project_dir,
        "SeedData",
        'import { useEffect, useState } from "react";\nimport { Database } from "lucide-react";\nimport api from "../lib/api";\n'
        'export default function SeedData(){const [manifest,setManifest]=useState(null);useEffect(()=>{api.get("/seed/manifest/").then(({data})=>setManifest(data)).catch(()=>setManifest({seed:"demo/seed-data.json"}));},[]);return <div className="p-6 space-y-6"><div className="flex items-center gap-3"><Database className="text-brand-400" /><div><h1 className="text-2xl font-bold">Seed Data</h1><p className="text-sm text-gray-400">Demo devices, readings, and anomaly fixtures for generated projects.</p></div></div><div className="rounded-2xl border border-gray-800 bg-gray-900 p-5 text-sm text-gray-300">Manifest: <span className="font-mono text-brand-300">{manifest?.seed || "demo/seed-data.json"}</span></div></div>;}\n',
    )


def generate_marketplace(project_dir: Path) -> None:
    plugins_dir = project_dir / "plugins"
    plugins_dir.mkdir(parents=True, exist_ok=True)
    (plugins_dir / "marketplace.json").write_text(
        '{\n'
        '  "plugins": [\n'
        '    {"name":"alerts-pro","category":"notifications","description":"Extended alert routing"},\n'
        '    {"name":"fleet-pro","category":"operations","description":"Advanced fleet orchestration"}\n'
        '  ]\n'
        '}\n',
        encoding="utf-8",
    )
    (plugins_dir / "README.md").write_text("# Plugin Marketplace\n\nPlace community or internal plugins in this directory.\n", encoding="utf-8")
    ensure_react_page(
        project_dir,
        "Marketplace",
        'import { useEffect, useState } from "react";\nimport { Puzzle } from "lucide-react";\n'
        'export default function Marketplace(){const [items,setItems]=useState([]);useEffect(()=>{fetch("/plugins/marketplace.json").then((res)=>res.json()).then((data)=>setItems(data.plugins||[])).catch(()=>setItems([]));},[]);return <div className="p-6 space-y-6"><div className="flex items-center gap-3"><Puzzle className="text-brand-400" /><div><h1 className="text-2xl font-bold">Marketplace</h1><p className="text-sm text-gray-400">Local plugin catalog scaffold for community and internal add-ons.</p></div></div><div className="grid gap-4 lg:grid-cols-2">{items.map((item)=><div key={item.name} className="rounded-2xl border border-gray-800 bg-gray-900 p-5"><p className="text-lg font-semibold">{item.name}</p><p className="mt-2 text-sm text-gray-400">{item.category}</p><p className="mt-3 text-sm text-gray-300">{item.description}</p></div>)}</div></div>;}\n',
    )
    patch_catalog_navigation(project_dir, ("marketplace",))


def patch_react_navigation(project_dir: Path) -> None:
    """Alias for patch_catalog_navigation — updates React navigation with registered features."""
    patch_catalog_navigation(project_dir)
