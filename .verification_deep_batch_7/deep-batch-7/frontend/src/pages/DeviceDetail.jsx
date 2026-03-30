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
