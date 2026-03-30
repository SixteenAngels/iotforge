import { Link, useLocation } from "react-router-dom";
import { Activity, Archive, Bell, Boxes, Building2, Camera, Clock3, CloudCog, Cpu, CreditCard, Download, FileText, Gauge, KeyRound, LayoutDashboard, LockKeyhole, LogOut, Map, Shield, TrendingUp, Webhook, Wifi, Workflow, Wrench } from "lucide-react";
import { useAuth } from "../hooks/useAuth";

export default function Layout({ children, projectName }) {
  const { logout } = useAuth();
  const loc = useLocation();

  const nav = [
    { to: "/",        label: "Dashboard", icon: LayoutDashboard },
    { to: "/anomalies", label: "Anomalies", icon: Activity },
    { to: "/hardening", label: "Hardening", icon: Shield },
    { to: "/notebooks", label: "Notebooks", icon: FileText },
    { to: "/timeseries", label: "Timeseries", icon: Activity },
    { to: "/digitaltwin", label: "Digital Twin", icon: Workflow },
    { to: "/rootcause", label: "Root Cause", icon: Activity },
    { to: "/classifier", label: "Classifier", icon: Cpu },
    { to: "/secrets", label: "Secrets", icon: KeyRound },
    { to: "/provisioning", label: "Provisioning", icon: Cpu },
    { to: "/forecasting", label: "Forecasting", icon: TrendingUp },
    { to: "/sso", label: "SSO", icon: LockKeyhole },
    { to: "/billing", label: "Billing", icon: CreditCard },
    { to: "/camera", label: "Camera", icon: Camera },
    { to: "/observability", label: "Observability", icon: Activity },
    { to: "/backups", label: "Backups", icon: Archive },
    { to: "/energy", label: "Energy", icon: Gauge },
    { to: "/device-auth", label: "Device Auth", icon: KeyRound },
    { to: "/multi-tenant", label: "Multi-Tenant", icon: Building2 },
    { to: "/maintenance", label: "Maintenance", icon: Wrench },
    { to: "/audit", label: "Audit", icon: FileText },
    { to: "/webhooks", label: "Webhooks", icon: Webhook },
    { to: "/maps", label: "Maps", icon: Map },
    { to: "/notifications", label: "Notifications", icon: Bell },
    { to: "/scheduler", label: "Scheduler", icon: Clock3 },
    { to: "/rules", label: "Rules", icon: Workflow },
    { to: "/rbac", label: "RBAC", icon: Shield },
    { to: "/export", label: "Export", icon: Download },
    { to: "/shadow", label: "Shadow", icon: CloudCog },
    { to: "/fleet", label: "Fleet", icon: Boxes },
  ];

  return (
    <div className="flex h-screen bg-gray-950">
      {/* Sidebar */}
      <aside className="w-56 bg-gray-900 border-r border-gray-800 flex flex-col">
        <div className="p-5 border-b border-gray-800">
          <div className="flex items-center gap-2">
            <Wifi className="text-brand-400" size={20} />
            <span className="font-bold text-brand-400 text-lg">{projectName}</span>
          </div>
        </div>
        <nav className="flex-1 p-3 space-y-1">
          {nav.map((n) => (
            <Link key={n.to} to={n.to}
              className={`flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${
                loc.pathname === n.to
                  ? "bg-brand-500/20 text-brand-400 font-medium"
                  : "text-gray-400 hover:text-gray-100 hover:bg-gray-800"
              }`}>
              <n.icon size={16} />{n.label}
            </Link>
          ))}
        </nav>
        <button onClick={logout}
          className="flex items-center gap-2 p-4 text-gray-500 hover:text-gray-300 text-sm border-t border-gray-800">
          <LogOut size={14} /> Logout
        </button>
      </aside>

      {/* Main */}
      <main className="flex-1 overflow-auto">{children}</main>
    </div>
  );
}
