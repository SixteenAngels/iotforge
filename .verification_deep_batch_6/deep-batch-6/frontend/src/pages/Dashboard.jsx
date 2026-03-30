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
