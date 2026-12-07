
import { useState, useCallback } from "react";

import {
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import AuthPage from "./pages/AuthPage";
import Dashboard from "./pages/Dashboard";
import DashboardLayout from "./layouts/DashboardLayout";

export default function App() {
  const [token, setToken] = useState(null);

  const logout = useCallback(() => {
    setToken(null);
  }, []);

  return (
    <Routes>

      <Route
        path="/"
        element={
          <Navigate
            to={token ? "/dashboard" : "/login"}
            replace
          />
        }
      />

      <Route
        path="/login"
        element={
          token ? (
            <Navigate to="/dashboard" replace />
          ) : (
            <AuthPage
              key="login"
              mode="login"
              onLogin={setToken}
            />
          )
        }
      />

      <Route
        path="/register"
        element={
          token ? (
            <Navigate to="/dashboard" replace />
          ) : (
            <AuthPage
              key="register"
              mode="register"
              onLogin={setToken}
            />
          )
        }
      />

      <Route
        element={
          token ? (
            <DashboardLayout onLogout={logout} />
          ) : (
            <Navigate to="/login" replace />
          )
        }
      >

        <Route
          path="/dashboard"
          element={
            <Dashboard
              token={token}
              onLogout={logout}
            />
          }
        />

      </Route>

      <Route
        path="*"
        element={<Navigate to="/" replace />}
      />

    </Routes>
  );
}
