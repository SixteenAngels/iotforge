import { Routes, Route, Navigate } from "react-router-dom";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import DeviceDetail from "./pages/DeviceDetail";
import Anomalies from "./pages/Anomalies";
import Login from "./pages/Login";
import Hardening from "./pages/Hardening";
import Notebooks from "./pages/Notebooks";
import Timeseries from "./pages/Timeseries";
import DigitalTwin from "./pages/DigitalTwin";
import RootCause from "./pages/RootCause";
import Classifier from "./pages/Classifier";
import Secrets from "./pages/Secrets";
import Provisioning from "./pages/Provisioning";
import Forecasting from "./pages/Forecasting";
import SSO from "./pages/SSO";
import Billing from "./pages/Billing";
import Camera from "./pages/Camera";
import Observability from "./pages/Observability";
import Backups from "./pages/Backups";
import Energy from "./pages/Energy";
import DeviceAuth from "./pages/DeviceAuth";
import MultiTenant from "./pages/MultiTenant";
import Maintenance from "./pages/Maintenance";
import Audit from "./pages/Audit";
import Webhooks from "./pages/Webhooks";
import Maps from "./pages/Maps";
import Notifications from "./pages/Notifications";
import Scheduler from "./pages/Scheduler";
import Rules from "./pages/Rules";
import RBAC from "./pages/RBAC";
import ExportPage from "./pages/ExportPage";
import Shadow from "./pages/Shadow";
import Fleet from "./pages/Fleet";
import { useAuth } from "./hooks/useAuth";

export default function App() {
  const { token } = useAuth();
  if (!token) return <Login />;
  return (
    <Layout projectName="deep-batch-8">
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/devices/:id" element={<DeviceDetail />} />
        <Route path="/anomalies" element={<Anomalies />} />
        <Route path="/fleet" element={<Fleet />} />
        <Route path="/shadow" element={<Shadow />} />
        <Route path="/export" element={<ExportPage />} />
        <Route path="/rbac" element={<RBAC />} />
        <Route path="/rules" element={<Rules />} />
        <Route path="/scheduler" element={<Scheduler />} />
        <Route path="/notifications" element={<Notifications />} />
        <Route path="/maps" element={<Maps />} />
        <Route path="/webhooks" element={<Webhooks />} />
        <Route path="/audit" element={<Audit />} />
        <Route path="/maintenance" element={<Maintenance />} />
        <Route path="/multi-tenant" element={<MultiTenant />} />
        <Route path="/device-auth" element={<DeviceAuth />} />
        <Route path="/energy" element={<Energy />} />
        <Route path="/backups" element={<Backups />} />
        <Route path="/observability" element={<Observability />} />
        <Route path="/camera" element={<Camera />} />
        <Route path="/billing" element={<Billing />} />
        <Route path="/sso" element={<SSO />} />
        <Route path="/forecasting" element={<Forecasting />} />
        <Route path="/provisioning" element={<Provisioning />} />
        <Route path="/secrets" element={<Secrets />} />
        <Route path="/classifier" element={<Classifier />} />
        <Route path="/rootcause" element={<RootCause />} />
        <Route path="/digitaltwin" element={<DigitalTwin />} />
        <Route path="/timeseries" element={<Timeseries />} />
        <Route path="/notebooks" element={<Notebooks />} />
        <Route path="/hardening" element={<Hardening />} />
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </Layout>
  );
}
