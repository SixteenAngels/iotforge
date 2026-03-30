import { Link, useLocation } from "react-router-dom";
import { Activity, Archive, Bell, Boxes, Building2, Camera, Clock3, CloudCog, Cpu, CreditCard, Database, Download, FileText, Gauge, KeyRound, LayoutDashboard, LockKeyhole, LogOut, Map, Puzzle, Shield, TrendingUp, Webhook, Wifi, Workflow, Wrench } from "lucide-react";
import { useAuth } from "../hooks/useAuth";

export default function Layout({ children, projectName }) {
  const { logout } = useAuth();
  const loc = useLocation();

  const nav = [
    { to: "/",        label: "Dashboard", icon: LayoutDashboard },
    { to: "/anomalies", label: "Anomalies", icon: Activity },
    { to: "/marketplace", label: "Marketplace", icon: Puzzle },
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
