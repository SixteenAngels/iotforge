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
