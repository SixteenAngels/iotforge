import { useState } from "react";
import { Wifi } from "lucide-react";
import { useAuth } from "../hooks/useAuth";

export default function Login() {
  const { login } = useAuth();
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setLoading(true); setError("");
    try { await login(form.username, form.password); }
    catch { setError("Invalid credentials"); }
    finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen bg-gray-950 flex items-center justify-center">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <Wifi className="mx-auto text-brand-400 mb-3" size={40} />
          <h1 className="text-2xl font-bold">deep-batch-9b</h1>
          <p className="text-gray-400 text-sm mt-1">IoT Dashboard</p>
        </div>
        <form onSubmit={submit} className="bg-gray-900 border border-gray-800 rounded-xl p-6 space-y-4">
          {["username","password"].map((f) => (
            <div key={f}>
              <label className="block text-sm text-gray-400 mb-1 capitalize">{f}</label>
              <input type={f === "password" ? "password" : "text"}
                value={form[f]} onChange={(e) => setForm((p) => ({...p, [f]: e.target.value}))}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-brand-500"
                required />
            </div>
          ))}
          {error && <p className="text-red-400 text-sm">{error}</p>}
          <button type="submit" disabled={loading}
            className="w-full bg-brand-500 hover:bg-brand-600 disabled:opacity-50 py-2 rounded-lg text-sm font-medium">
            {loading ? "Signing in…" : "Sign in"}
          </button>
        </form>
      </div>
    </div>
  );
}
