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
