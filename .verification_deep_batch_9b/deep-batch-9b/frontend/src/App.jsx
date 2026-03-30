import { Routes, Route, Navigate } from "react-router-dom";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import DeviceDetail from "./pages/DeviceDetail";
import Anomalies from "./pages/Anomalies";
import Login from "./pages/Login";
import Marketplace from "./pages/Marketplace";
import { useAuth } from "./hooks/useAuth";

export default function App() {
  const { token } = useAuth();
  if (!token) return <Login />;
  return (
    <Layout projectName="deep-batch-9b">
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/devices/:id" element={<DeviceDetail />} />
        <Route path="/anomalies" element={<Anomalies />} />
        <Route path="/marketplace" element={<Marketplace />} />
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </Layout>
  );
}
