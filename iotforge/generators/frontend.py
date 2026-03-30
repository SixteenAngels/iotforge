"""React frontend generator — full IoT dashboard."""

from pathlib import Path


def _package_json(project_name: str) -> str:
    return f"""\
{{
  "name": "{project_name}-frontend",
  "version": "0.1.0",
  "private": true,
  "scripts": {{
    "dev":     "vite",
    "build":   "vite build",
    "preview": "vite preview"
  }},
  "dependencies": {{
    "react":             "^18.2",
    "react-dom":         "^18.2",
    "react-router-dom":  "^6.22",
    "recharts":          "^2.12",
    "mqtt":              "^5.3",
    "axios":             "^1.6",
    "lucide-react":      "^0.378"
  }},
  "devDependencies": {{
    "@types/react":      "^18.2",
    "@vitejs/plugin-react": "^4.2",
    "vite":              "^5.2",
    "tailwindcss":       "^3.4",
    "autoprefixer":      "^10.4",
    "postcss":           "^8.4"
  }}
}}
"""


def _vite_config() -> str:
    return """\
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": { target: "http://localhost:8000", changeOrigin: true },
      "/ws":  { target: "ws://localhost:8000",   ws: true },
    },
  },
});
"""


def _tailwind_config() -> str:
    return """\
/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        brand: { 400: "#34d399", 500: "#10b981", 600: "#059669" },
      },
    },
  },
  plugins: [],
};
"""


def _index_html(project_name: str) -> str:
    return f"""\
<!DOCTYPE html>
<html lang="en" class="dark">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{project_name} Dashboard</title>
  </head>
  <body class="bg-gray-950 text-gray-100">
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
"""


def _main_jsx() -> str:
    return """\
import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import App from "./App";
import { AuthProvider } from "./hooks/useAuth";
import "./index.css";

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <AuthProvider>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </AuthProvider>
  </React.StrictMode>
);
"""


def _index_css() -> str:
    return """\
@tailwind base;
@tailwind components;
@tailwind utilities;

* { box-sizing: border-box; }

::-webkit-scrollbar       { width: 6px; }
::-webkit-scrollbar-track { background: #111827; }
::-webkit-scrollbar-thumb { background: #374151; border-radius: 3px; }
"""


def _app_jsx(project_name: str) -> str:
    return f"""\
import {{ Routes, Route, Navigate }} from "react-router-dom";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import DeviceDetail from "./pages/DeviceDetail";
import Anomalies from "./pages/Anomalies";
import Login from "./pages/Login";
import {{ useAuth }} from "./hooks/useAuth";

export default function App() {{
  const {{ token }} = useAuth();
  if (!token) return <Login />;
  return (
    <Layout projectName="{project_name}">
      <Routes>
        <Route path="/" element={{<Dashboard />}} />
        <Route path="/devices/:id" element={{<DeviceDetail />}} />
        <Route path="/anomalies" element={{<Anomalies />}} />
        <Route path="*" element={{<Navigate to="/" />}} />
      </Routes>
    </Layout>
  );
}}
"""


def _layout_jsx(project_name: str) -> str:
    return f"""\
import {{ Link, useLocation }} from "react-router-dom";
import {{ Activity, Boxes, CloudCog, Download, LayoutDashboard, LogOut, Shield, Wifi }} from "lucide-react";
import {{ useAuth }} from "../hooks/useAuth";

export default function Layout({{ children, projectName }}) {{
  const {{ logout }} = useAuth();
  const loc = useLocation();

  const nav = [
    {{ to: "/",        label: "Dashboard", icon: LayoutDashboard }},
    {{ to: "/anomalies", label: "Anomalies", icon: Activity }},
  ];

  return (
    <div className="flex h-screen bg-gray-950">
      {{/* Sidebar */}}
      <aside className="w-56 bg-gray-900 border-r border-gray-800 flex flex-col">
        <div className="p-5 border-b border-gray-800">
          <div className="flex items-center gap-2">
            <Wifi className="text-brand-400" size={{20}} />
            <span className="font-bold text-brand-400 text-lg">{{projectName}}</span>
          </div>
        </div>
        <nav className="flex-1 p-3 space-y-1">
          {{nav.map((n) => (
            <Link key={{n.to}} to={{n.to}}
              className={{`flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${{
                loc.pathname === n.to
                  ? "bg-brand-500/20 text-brand-400 font-medium"
                  : "text-gray-400 hover:text-gray-100 hover:bg-gray-800"
              }}`}}>
              <n.icon size={{16}} />{{n.label}}
            </Link>
          ))}}
        </nav>
        <button onClick={{logout}}
          className="flex items-center gap-2 p-4 text-gray-500 hover:text-gray-300 text-sm border-t border-gray-800">
          <LogOut size={{14}} /> Logout
        </button>
      </aside>

      {{/* Main */}}
      <main className="flex-1 overflow-auto">{{children}}</main>
    </div>
  );
}}
"""


def _anomalies_jsx() -> str:
    return """\
import { useEffect, useState } from "react";
import { ShieldAlert } from "lucide-react";
import api from "../lib/api";

export default function Anomalies() {
  const [items, setItems] = useState([]);

  useEffect(() => {
    api.get("/anomaly/anomalies/")
      .then(({ data }) => setItems(data.results || data))
      .catch(() => setItems([]));
  }, []);

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center gap-3">
        <ShieldAlert className="text-brand-400" />
        <div>
          <h1 className="text-2xl font-bold">Anomalies</h1>
          <p className="text-sm text-gray-400">Review flagged outliers and severity bands.</p>
        </div>
      </div>
      <div className="rounded-2xl border border-gray-800 bg-gray-900 overflow-hidden">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-gray-800 text-left text-gray-500">
              <th className="px-4 py-3">Device</th>
              <th className="px-4 py-3">Field</th>
              <th className="px-4 py-3">Severity</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.id} className="border-b border-gray-800/50">
                <td className="px-4 py-3">{item.device_id}</td>
                <td className="px-4 py-3">{item.field}</td>
                <td className="px-4 py-3 capitalize">{item.severity}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
"""


def _dashboard_jsx() -> str:
    return """\
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Cpu, Wifi, WifiOff, Activity, RefreshCw } from "lucide-react";
import api from "../lib/api";
import { useMqtt } from "../hooks/useMqtt";

export default function Dashboard() {
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchDevices = async () => {
    try {
      const { data } = await api.get("/devices/");
      setDevices(data.results || data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchDevices(); }, []);

  // Live MQTT updates — mark device online when we get data
  useMqtt("+/status", (topic, payload) => {
    const device_id = topic.split("/")[0];
    setDevices((prev) =>
      prev.map((d) => d.device_id === device_id
        ? { ...d, is_online: payload.status === "online", last_seen: new Date().toISOString() }
        : d
      )
    );
  });

  const online  = devices.filter((d) => d.is_online).length;
  const offline = devices.length - online;

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <button onClick={fetchDevices} className="flex items-center gap-2 px-3 py-1.5 text-sm bg-gray-800 hover:bg-gray-700 rounded-lg">
          <RefreshCw size={14} /> Refresh
        </button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4">
        {[
          { label: "Total Devices", value: devices.length, icon: Cpu,     color: "text-blue-400"  },
          { label: "Online",        value: online,          icon: Wifi,    color: "text-brand-400" },
          { label: "Offline",       value: offline,         icon: WifiOff, color: "text-red-400"   },
        ].map((s) => (
          <div key={s.label} className="bg-gray-900 border border-gray-800 rounded-xl p-5">
            <div className="flex items-center justify-between mb-3">
              <span className="text-gray-400 text-sm">{s.label}</span>
              <s.icon size={18} className={s.color} />
            </div>
            <span className="text-3xl font-bold">{s.value}</span>
          </div>
        ))}
      </div>

      {/* Device grid */}
      {loading ? (
        <div className="text-gray-500 text-center py-12">Loading devices…</div>
      ) : devices.length === 0 ? (
        <div className="text-center py-16 text-gray-500">
          <Cpu size={48} className="mx-auto mb-4 opacity-30" />
          <p>No devices yet. Flash your firmware and they'll appear here.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {devices.map((d) => <DeviceCard key={d.device_id} device={d} />)}
        </div>
      )}
    </div>
  );
}

function DeviceCard({ device: d }) {
  return (
    <Link to={`/devices/${d.device_id}`}
      className="block bg-gray-900 border border-gray-800 rounded-xl p-5 hover:border-brand-500/50 transition-colors">
      <div className="flex items-start justify-between mb-3">
        <div>
          <p className="font-semibold">{d.name}</p>
          <p className="text-xs text-gray-500">{d.device_id}</p>
        </div>
        <span className={`flex items-center gap-1 text-xs px-2 py-0.5 rounded-full ${
          d.is_online ? "bg-brand-500/20 text-brand-400" : "bg-gray-800 text-gray-500"
        }`}>
          <span className={`w-1.5 h-1.5 rounded-full ${d.is_online ? "bg-brand-400 animate-pulse" : "bg-gray-600"}`} />
          {d.is_online ? "Online" : "Offline"}
        </span>
      </div>
      <div className="flex items-center gap-3 text-sm text-gray-400">
        <span className="flex items-center gap-1"><Cpu size={12} />{d.board}</span>
        <span className="flex items-center gap-1"><Activity size={12} />{d.readings_count} readings</span>
      </div>
      {d.latest_reading && (
        <div className="mt-3 pt-3 border-t border-gray-800 text-xs text-gray-500">
          Latest: {JSON.stringify(d.latest_reading?.payload || {}).slice(0, 60)}…
        </div>
      )}
    </Link>
  );
}
"""


def _device_detail_jsx() -> str:
    return """\
import { useEffect, useState, useCallback } from "react";
import { useParams } from "react-router-dom";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from "recharts";
import { Send, Activity } from "lucide-react";
import api from "../lib/api";
import { useMqtt } from "../hooks/useMqtt";

const COLORS = ["#10b981","#60a5fa","#f59e0b","#f43f5e","#a78bfa"];

export default function DeviceDetail() {
  const { id } = useParams();
  const [device,   setDevice]   = useState(null);
  const [readings, setReadings] = useState([]);
  const [cmd,      setCmd]      = useState("ping");
  const [sending,  setSending]  = useState(false);

  const fetchData = useCallback(async () => {
    const [{ data: dev }, { data: rdgs }] = await Promise.all([
      api.get(`/devices/${id}/`),
      api.get(`/devices/${id}/readings/?limit=60`),
    ]);
    setDevice(dev);
    setReadings(rdgs.reverse());
  }, [id]);

  useEffect(() => { fetchData(); }, [fetchData]);

  // Live readings via MQTT
  useMqtt(`${id}/data`, (_, payload) => {
    setReadings((prev) => [...prev.slice(-59), { ...payload, recorded_at: new Date().toISOString() }]);
  });

  const sendCommand = async () => {
    setSending(true);
    try { await api.post(`/devices/${id}/command/`, { cmd }); }
    catch (e) { alert(e.message); }
    finally { setSending(false); }
  };

  // Extract numeric fields from readings for chart
  const chartKeys = readings.length > 0
    ? Object.keys(readings[0]).filter((k) => typeof readings[0][k] === "number" && !["uptime_ms","uptime_s"].includes(k))
    : [];

  const chartData = readings.map((r) => ({
    time: new Date(r.recorded_at).toLocaleTimeString(),
    ...Object.fromEntries(chartKeys.map((k) => [k, r[k] ?? r.payload?.[k]])),
  }));

  if (!device) return <div className="p-6 text-gray-500">Loading…</div>;

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">{device.name}</h1>
          <p className="text-gray-400 text-sm">{device.device_id} · {device.board}</p>
        </div>
        <span className={`px-3 py-1 rounded-full text-sm ${device.is_online ? "bg-brand-500/20 text-brand-400" : "bg-gray-800 text-gray-500"}`}>
          {device.is_online ? "● Online" : "○ Offline"}
        </span>
      </div>

      {/* Live chart */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
        <h2 className="text-sm font-semibold text-gray-400 mb-4 flex items-center gap-2">
          <Activity size={14} /> Live Sensor Data
        </h2>
        {chartData.length === 0 ? (
          <p className="text-gray-600 text-sm text-center py-8">No readings yet.</p>
        ) : (
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis dataKey="time" tick={{ fill: "#6b7280", fontSize: 11 }} />
              <YAxis tick={{ fill: "#6b7280", fontSize: 11 }} />
              <Tooltip contentStyle={{ background: "#111827", border: "1px solid #374151", borderRadius: 8 }} />
              <Legend />
              {chartKeys.map((k, i) => (
                <Line key={k} type="monotone" dataKey={k} stroke={COLORS[i % COLORS.length]}
                  dot={false} strokeWidth={2} />
              ))}
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>

      {/* Send command */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
        <h2 className="text-sm font-semibold text-gray-400 mb-4 flex items-center gap-2">
          <Send size={14} /> Send Command
        </h2>
        <div className="flex gap-3">
          <select value={cmd} onChange={(e) => setCmd(e.target.value)}
            className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm flex-1">
            {["ping", "restart", "calibrate", "sleep"].map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
          <button onClick={sendCommand} disabled={sending}
            className="px-4 py-2 bg-brand-500 hover:bg-brand-600 disabled:opacity-50 rounded-lg text-sm font-medium">
            {sending ? "Sending…" : "Send"}
          </button>
        </div>
      </div>

      {/* Readings table */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
        <h2 className="text-sm font-semibold text-gray-400 mb-4">Recent Readings</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-gray-500 text-left border-b border-gray-800">
                <th className="pb-2">Time</th>
                <th className="pb-2">Payload</th>
              </tr>
            </thead>
            <tbody>
              {readings.slice(-10).reverse().map((r, i) => (
                <tr key={i} className="border-b border-gray-800/50">
                  <td className="py-2 text-gray-500">{new Date(r.recorded_at).toLocaleTimeString()}</td>
                  <td className="py-2 font-mono text-xs text-gray-300">{JSON.stringify(r.payload || r).slice(0, 80)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
"""


def _login_jsx(project_name: str) -> str:
    return f"""\
import {{ useState }} from "react";
import {{ Wifi }} from "lucide-react";
import {{ useAuth }} from "../hooks/useAuth";

export default function Login() {{
  const {{ login }} = useAuth();
  const [form, setForm] = useState({{ username: "", password: "" }});
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {{
    e.preventDefault();
    setLoading(true); setError("");
    try {{ await login(form.username, form.password); }}
    catch {{ setError("Invalid credentials"); }}
    finally {{ setLoading(false); }}
  }};

  return (
    <div className="min-h-screen bg-gray-950 flex items-center justify-center">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <Wifi className="mx-auto text-brand-400 mb-3" size={{40}} />
          <h1 className="text-2xl font-bold">{project_name}</h1>
          <p className="text-gray-400 text-sm mt-1">IoT Dashboard</p>
        </div>
        <form onSubmit={{submit}} className="bg-gray-900 border border-gray-800 rounded-xl p-6 space-y-4">
          {{["username","password"].map((f) => (
            <div key={{f}}>
              <label className="block text-sm text-gray-400 mb-1 capitalize">{{f}}</label>
              <input type={{f === "password" ? "password" : "text"}}
                value={{form[f]}} onChange={{(e) => setForm((p) => ({{...p, [f]: e.target.value}}))}}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-brand-500"
                required />
            </div>
          ))}}
          {{error && <p className="text-red-400 text-sm">{{error}}</p>}}
          <button type="submit" disabled={{loading}}
            className="w-full bg-brand-500 hover:bg-brand-600 disabled:opacity-50 py-2 rounded-lg text-sm font-medium">
            {{loading ? "Signing in…" : "Sign in"}}
          </button>
        </form>
      </div>
    </div>
  );
}}
"""


def _use_auth_hook() -> str:
    return """\
import { useState, createContext, useContext } from "react";
import api from "../lib/api";

const AuthCtx = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(localStorage.getItem("iotforge_token"));

  const login = async (username, password) => {
    const { data } = await api.post("/auth/token/", { username, password });
    const t = data.access || data.token;
    localStorage.setItem("iotforge_token", t);
    setToken(t);
  };

  const logout = () => {
    localStorage.removeItem("iotforge_token");
    setToken(null);
  };

  return <AuthCtx.Provider value={{ token, login, logout }}>{children}</AuthCtx.Provider>;
}

export const useAuth = () => useContext(AuthCtx);
"""


def _use_mqtt_hook() -> str:
    return """\
import { useEffect, useRef } from "react";
import mqtt from "mqtt";

const BROKER_URL = import.meta.env.VITE_MQTT_WS_URL || "ws://localhost:9001";
let sharedClient = null;
const subscribers = new Map();

function getClient() {
  if (!sharedClient || sharedClient.disconnected) {
    sharedClient = mqtt.connect(BROKER_URL);
    sharedClient.on("message", (topic, buf) => {
      try {
        const payload = JSON.parse(buf.toString());
        subscribers.forEach((cb, filter) => {
          if (topicMatchesFilter(topic, filter)) cb(topic, payload);
        });
      } catch {}
    });
  }
  return sharedClient;
}

function topicMatchesFilter(topic, filter) {
  const tp = topic.split("/");
  const fp = filter.split("/");
  return fp.every((seg, i) => seg === "+" || seg === "#" || seg === tp[i]) && tp.length >= fp.length;
}

export function useMqtt(topicFilter, onMessage) {
  const cbRef = useRef(onMessage);
  cbRef.current = onMessage;

  useEffect(() => {
    const client = getClient();
    client.subscribe(topicFilter);
    const key = `${topicFilter}-${Math.random()}`;
    subscribers.set(key, (...args) => cbRef.current(...args));
    return () => {
      subscribers.delete(key);
      client.unsubscribe(topicFilter);
    };
  }, [topicFilter]);
}
"""


def _api_lib(backend: str) -> str:
    base = "/api" if backend in ("django", "fastapi") else "/api"
    return f"""\
import axios from "axios";

const api = axios.create({{ baseURL: "{base}" }});

api.interceptors.request.use((cfg) => {{
  const token = localStorage.getItem("iotforge_token");
  if (token) cfg.headers.Authorization = `Bearer ${{token}}`;
  return cfg;
}});

api.interceptors.response.use(
  (r) => r,
  (err) => {{
    if (err.response?.status === 401) {{
      localStorage.removeItem("iotforge_token");
      window.location.reload();
    }}
    return Promise.reject(err);
  }}
);

export default api;
"""


def _env_local() -> str:
    return """\
VITE_API_URL=http://localhost:8000
VITE_MQTT_WS_URL=ws://localhost:9001
"""


# ── Vue.js ──────────────────────────────────────────────────────────────────

def _vue_package_json(project_name: str) -> str:
    return f"""\
{{
  "name": "{project_name}-frontend",
  "version": "0.1.0",
  "private": true,
  "scripts": {{
    "dev":     "vite",
    "build":   "vite build",
    "preview": "vite preview"
  }},
  "dependencies": {{
    "vue":               "^3.4",
    "vue-router":        "^4.3",
    "pinia":             "^2.1",
    "axios":             "^1.6",
    "mqtt":              "^5.3",
    "chart.js":          "^4.4",
    "vue-chartjs":       "^5.3"
  }},
  "devDependencies": {{
    "@vitejs/plugin-vue": "^5.0",
    "vite":              "^5.2",
    "tailwindcss":       "^3.4",
    "autoprefixer":      "^10.4",
    "postcss":           "^8.4",
    "@types/node":       "^20.11"
  }}
}}
"""


def _vue_vite_config() -> str:
    return """\
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      "/api": { target: "http://localhost:8000", changeOrigin: true },
      "/ws":  { target: "ws://localhost:8000",   ws: true },
    },
  },
});
"""


def _vue_index_html(project_name: str) -> str:
    return f"""\
<!DOCTYPE html>
<html lang="en" class="dark">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{project_name} Dashboard</title>
  </head>
  <body class="bg-gray-950 text-gray-100">
    <div id="app"></div>
    <script type="module" src="/src/main.js"></script>
  </body>
</html>
"""


def _vue_main_js() -> str:
    return """\
import { createApp } from "vue";
import { createRouter, createWebHistory } from "vue-router";
import { createPinia } from "pinia";
import App from "./App.vue";
import "./index.css";

import Dashboard from "./views/Dashboard.vue";
import DeviceDetail from "./views/DeviceDetail.vue";
import Login from "./views/Login.vue";

const routes = [
  { path: "/", component: Dashboard },
  { path: "/devices/:id", component: DeviceDetail },
  { path: "/login", component: Login },
  { path: "/:pathMatch(.*)*", redirect: "/" },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

const app = createApp(App);
app.use(createPinia());
app.use(router);
app.mount("#app");
"""


def _vue_app_vue(project_name: str) -> str:
    return f"""\
<template>
  <div id="app">
    <router-view v-if="isAuthenticated" />
    <Login v-else />
  </div>
</template>

<script setup>
import {{ computed }} from "vue";
import {{ useAuthStore }} from "./stores/auth";
import Login from "./views/Login.vue";

const authStore = useAuthStore();
const isAuthenticated = computed(() => authStore.token);
</script>
"""


def _vue_dashboard_vue() -> str:
    return """\
<template>
  <div class="p-6">
    <h1 class="text-3xl font-bold mb-6">IoT Dashboard</h1>

    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
      <div class="bg-gray-800 p-6 rounded-lg">
        <h3 class="text-lg font-semibold mb-2">Total Devices</h3>
        <p class="text-3xl font-bold text-green-400">{{ devices.length }}</p>
      </div>
      <div class="bg-gray-800 p-6 rounded-lg">
        <h3 class="text-lg font-semibold mb-2">Active Sensors</h3>
        <p class="text-3xl font-bold text-blue-400">{{ activeSensors }}</p>
      </div>
      <div class="bg-gray-800 p-6 rounded-lg">
        <h3 class="text-lg font-semibold mb-2">Messages/Hour</h3>
        <p class="text-3xl font-bold text-purple-400">{{ messageRate }}</p>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div class="bg-gray-800 p-6 rounded-lg">
        <h3 class="text-lg font-semibold mb-4">Device Status</h3>
        <div class="space-y-3">
          <div v-for="device in devices" :key="device.id"
               class="flex justify-between items-center p-3 bg-gray-700 rounded">
            <span>{{ device.name }}</span>
            <span :class="device.online ? 'text-green-400' : 'text-red-400'">
              {{ device.online ? 'Online' : 'Offline' }}
            </span>
          </div>
        </div>
      </div>

      <div class="bg-gray-800 p-6 rounded-lg">
        <h3 class="text-lg font-semibold mb-4">Recent Activity</h3>
        <div class="space-y-2 text-sm">
          <div v-for="activity in recentActivity" :key="activity.id"
               class="text-gray-300">
            {{ activity.message }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import {{ ref, onMounted }} from "vue";

const devices = ref([
  {{ id: 1, name: "ESP32-01", online: true }},
  {{ id: 2, name: "ESP8266-01", online: false }},
  {{ id: 3, name: "RPi-01", online: true }},
]);

const activeSensors = ref(12);
const messageRate = ref(48);

const recentActivity = ref([
  {{ id: 1, message: "ESP32-01: Temperature reading 23.5°C" }},
  {{ id: 2, message: "RPi-01: Motion detected" }},
  {{ id: 3, message: "ESP8266-01: Connection lost" }},
]);

onMounted(() => {{
  // TODO: Connect to MQTT and fetch real data
}});
</script>
"""


def _vue_login_vue(project_name: str) -> str:
    return f"""\
<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-950">
    <div class="bg-gray-800 p-8 rounded-lg shadow-lg w-full max-w-md">
      <h2 class="text-2xl font-bold mb-6 text-center">{project_name} Dashboard</h2>

      <form @submit.prevent="handleLogin" class="space-y-4">
        <div>
          <label class="block text-sm font-medium mb-2">Username</label>
          <input v-model="username" type="text" required
                 class="w-full p-3 bg-gray-700 border border-gray-600 rounded focus:outline-none focus:border-green-400" />
        </div>

        <div>
          <label class="block text-sm font-medium mb-2">Password</label>
          <input v-model="password" type="password" required
                 class="w-full p-3 bg-gray-700 border border-gray-600 rounded focus:outline-none focus:border-green-400" />
        </div>

        <button type="submit" :disabled="loading"
                class="w-full bg-green-600 hover:bg-green-700 disabled:bg-gray-600 text-white font-medium py-3 px-4 rounded transition-colors">
          {{ loading ? 'Logging in...' : 'Login' }}
        </button>
      </form>

      <p class="mt-4 text-sm text-gray-400 text-center">
        Default credentials: admin / admin
      </p>
    </div>
  </div>
</template>

<script setup>
import {{ ref }} from "vue";
import {{ useRouter }} from "vue-router";
import {{ useAuthStore }} from "../stores/auth";

const router = useRouter();
const authStore = useAuthStore();

const username = ref("");
const password = ref("");
const loading = ref(false);

const handleLogin = async () => {{
  loading.value = true;
  try {{
    await authStore.login(username.value, password.value);
    router.push("/");
  }} catch (error) {{
    alert("Login failed: " + error.message);
  }} finally {{
    loading.value = false;
  }}
}};
</script>
"""


def _vue_device_detail_vue() -> str:
    return """\
<template>
  <div class="p-6">
    <div class="mb-6">
      <router-link to="/" class="text-green-400 hover:text-green-300">
        ← Back to Dashboard
      </router-link>
    </div>

    <h1 class="text-3xl font-bold mb-6">Device Details</h1>

    <div class="bg-gray-800 p-6 rounded-lg mb-6">
      <h3 class="text-xl font-semibold mb-4">{{ device.name }}</h3>
      <div class="grid grid-cols-2 gap-4">
        <div>
          <span class="text-gray-400">Status:</span>
          <span :class="device.online ? 'text-green-400' : 'text-red-400'">
            {{ device.online ? 'Online' : 'Offline' }}
          </span>
        </div>
        <div>
          <span class="text-gray-400">Last Seen:</span>
          <span>{{ device.lastSeen }}</span>
        </div>
      </div>
    </div>

    <div class="bg-gray-800 p-6 rounded-lg">
      <h3 class="text-xl font-semibold mb-4">Sensor Data</h3>
      <div class="space-y-4">
        <div v-for="sensor in device.sensors" :key="sensor.id"
             class="flex justify-between items-center p-3 bg-gray-700 rounded">
          <span>{{ sensor.name }}</span>
          <span class="font-mono">{{ sensor.value }} {{ sensor.unit }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import {{ ref, onMounted }} from "vue";
import {{ useRoute }} from "vue-router";

const route = useRoute();

const device = ref({{
  id: route.params.id,
  name: `Device ${{route.params.id}}`,
  online: true,
  lastSeen: "2 minutes ago",
  sensors: [
    {{ id: 1, name: "Temperature", value: "23.5", unit: "°C" }},
    {{ id: 2, name: "Humidity", value: "65", unit: "%" }},
    {{ id: 3, name: "Pressure", value: "1013", unit: "hPa" }},
  ],
}});

onMounted(() => {{
  // TODO: Fetch real device data
}});
</script>
"""


def _vue_auth_store() -> str:
    return """\
import { defineStore } from "pinia";
import axios from "axios";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    token: localStorage.getItem("token") || "",
    user: null,
  }),

  getters: {
    isAuthenticated: (state) => !!state.token,
  },

  actions: {
    async login(username, password) {
      try {
        const response = await axios.post("/api/auth/login", {
          username,
          password,
        });
        this.token = response.data.token;
        this.user = response.data.user;
        localStorage.setItem("token", this.token);
        axios.defaults.headers.common["Authorization"] = `Bearer ${this.token}`;
      } catch (error) {
        throw new Error("Invalid credentials");
      }
    },

    logout() {
      this.token = "";
      this.user = null;
      localStorage.removeItem("token");
      delete axios.defaults.headers.common["Authorization"];
    },
  },
});
"""


def generate_frontend(config: dict, root: Path):
    frontend_type = config.get("frontend")
    if frontend_type not in ("react", "vue"):
        return

    project_name = config["project_name"]
    backend = config.get("backend", "django")

    fe = root / "frontend"
    fe.mkdir(parents=True, exist_ok=True)

    if frontend_type == "react":
        # React frontend generation
        (fe / "package.json").write_text(_package_json(project_name), encoding='utf-8')
        (fe / "vite.config.js").write_text(_vite_config(), encoding='utf-8')
        (fe / "tailwind.config.js").write_text(_tailwind_config(), encoding='utf-8')
        (fe / "postcss.config.js").write_text(
            'export default { plugins: { tailwindcss: {}, autoprefixer: {} } };\n',
            encoding='utf-8'
        )
        (fe / "index.html").write_text(_index_html(project_name), encoding='utf-8')
        (fe / ".env.local").write_text(_env_local(), encoding='utf-8')

        src = fe / "src"
        src.mkdir(exist_ok=True)
        (src / "main.jsx").write_text(_main_jsx(), encoding='utf-8')
        (src / "index.css").write_text(_index_css(), encoding='utf-8')
        (src / "App.jsx").write_text(_app_jsx(project_name), encoding='utf-8')

        pages = src / "pages"
        pages.mkdir(exist_ok=True)
        (pages / "Dashboard.jsx").write_text(_dashboard_jsx(), encoding='utf-8')
        (pages / "DeviceDetail.jsx").write_text(_device_detail_jsx(), encoding='utf-8')
        (pages / "Anomalies.jsx").write_text(_anomalies_jsx(), encoding='utf-8')
        (pages / "Login.jsx").write_text(_login_jsx(project_name), encoding='utf-8')

        components = src / "components"
        components.mkdir(exist_ok=True)
        (components / "Layout.jsx").write_text(_layout_jsx(project_name), encoding='utf-8')

        hooks = src / "hooks"
        hooks.mkdir(exist_ok=True)
        (hooks / "useAuth.jsx").write_text(_use_auth_hook(), encoding='utf-8')
        (hooks / "useMqtt.js").write_text(_use_mqtt_hook(), encoding='utf-8')

    elif frontend_type == "vue":
        # Vue.js frontend generation
        (fe / "package.json").write_text(_vue_package_json(project_name), encoding='utf-8')
        (fe / "vite.config.js").write_text(_vue_vite_config(), encoding='utf-8')
        (fe / "tailwind.config.js").write_text(_tailwind_config(), encoding='utf-8')
        (fe / "postcss.config.js").write_text(
            'export default { plugins: { tailwindcss: {}, autoprefixer: {} } };\n',
            encoding='utf-8'
        )
        (fe / "index.html").write_text(_vue_index_html(project_name), encoding='utf-8')
        (fe / ".env.local").write_text(_env_local(), encoding='utf-8')

        src = fe / "src"
        src.mkdir(exist_ok=True)
        (src / "main.js").write_text(_vue_main_js(), encoding='utf-8')
        (src / "index.css").write_text(_index_css(), encoding='utf-8')
        (src / "App.vue").write_text(_vue_app_vue(project_name), encoding='utf-8')

        views = src / "views"
        views.mkdir(exist_ok=True)
        (views / "Dashboard.vue").write_text(_vue_dashboard_vue(), encoding='utf-8')
        (views / "DeviceDetail.vue").write_text(_vue_device_detail_vue(), encoding='utf-8')
        (views / "Login.vue").write_text(_vue_login_vue(project_name), encoding='utf-8')

        stores = src / "stores"
        stores.mkdir(exist_ok=True)
        (stores / "auth.js").write_text(_vue_auth_store(), encoding='utf-8')

    lib = src / "lib"
    lib.mkdir(exist_ok=True)
    (lib / "api.js").write_text(_api_lib(backend), encoding='utf-8')
