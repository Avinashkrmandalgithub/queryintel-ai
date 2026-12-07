import { useState, useEffect, useCallback, lazy, Suspense } from "react";

import { Routes, Route, Navigate } from "react-router-dom";

import { LoaderCircle } from "lucide-react";

import AuthPage from "./pages/AuthPage";
import DashboardLayout from "./layouts/DashboardLayout";
import { apiRequest } from "./services/api";

const Dashboard = lazy(() => import("./pages/Dashboard"));
const Chat = lazy(() => import("./pages/Chat"));
const Profile = lazy(() => import("./pages/Profile"));

function LoadingScreen() {
  return (
    <div className="flex min-h-40 flex-1 items-center justify-center">
      <LoaderCircle size={32} className="animate-spin text-teal-400" />
    </div>
  );
}

export default function App() {
  const [authenticated, setAuthenticated] = useState(false);
  const [checkingAuth, setCheckingAuth] = useState(true);
  const [authError, setAuthError] = useState("");

  const [retry, setRetry] = useState(0);

  const [theme, setTheme] = useState(() => {
    try {
      return localStorage.getItem("queryintel_theme") === "light"
        ? "light"
        : "dark";
    } catch {
      return "dark";
    }
  });

  useEffect(() => {
    document.documentElement.dataset.theme = theme;

    try {
      localStorage.setItem("queryintel_theme", theme);
    } catch {
      // Theme still works if storage is unavailable
    }
  }, [theme]);

  function toggleTheme() {
    setTheme((previous) => (previous === "dark" ? "light" : "dark"));
  }

  // Restore browser authentication after page refresh
  useEffect(() => {
    const controller = new AbortController();

    async function restoreSession() {
      setCheckingAuth(true);
      setAuthError("");

      try {
        await apiRequest("/auth/me", {
          signal: controller.signal,
        });

        if (!controller.signal.aborted) {
          setAuthenticated(true);
        }
      } catch (err) {
        if (controller.signal.aborted) return;

        setAuthenticated(false);

        if (err.status !== 401) {
          setAuthError("Unable to connect to the authentication service.");
        }
      } finally {
        if (!controller.signal.aborted) {
          setCheckingAuth(false);
        }
      }
    }

    restoreSession();

    return () => controller.abort();
  }, [retry]);

  const handleLogin = useCallback(() => {
    setAuthError("");
    setAuthenticated(true);
  }, []);

  const logout = useCallback(async () => {
    try {
      await apiRequest("/auth/logout", {
        method: "POST",
      });

      setAuthenticated(false);
      setAuthError("");
    } catch {
      setAuthError("Sign out failed. Please retry.");
    }
  }, []);

  if (checkingAuth) {
    return (
      <div className="flex min-h-screen">
        <LoadingScreen />
      </div>
    );
  }

  return (
    <>
      {authError && (
        <div
          role="alert"
          className="fixed inset-x-3 top-3 z-100 mx-auto max-w-lg rounded-xl border border-red-500/30 bg-slate-900 p-4 text-sm text-red-400 shadow-xl"
        >
          {authError}

          {!authenticated && (
            <button
              onClick={() => setRetry((value) => value + 1)}
              className="ml-3 font-semibold text-teal-400"
            >
              Retry
            </button>
          )}
        </div>
      )}

      <Suspense fallback={<LoadingScreen />}>
        <Routes>
          <Route
            path="/"
            element={
              <Navigate to={authenticated ? "/dashboard" : "/login"} replace />
            }
          />

          <Route
            path="/login"
            element={
              authenticated ? (
                <Navigate to="/dashboard" replace />
              ) : (
                <AuthPage key="login" mode="login" onLogin={handleLogin} />
              )
            }
          />

          <Route
            path="/register"
            element={
              authenticated ? (
                <Navigate to="/dashboard" replace />
              ) : (
                <AuthPage
                  key="register"
                  mode="register"
                  onLogin={handleLogin}
                />
              )
            }
          />

          <Route
            element={
              authenticated ? (
                <DashboardLayout
                  onLogout={logout}
                  theme={theme}
                  onToggleTheme={toggleTheme}
                />
              ) : (
                <Navigate to="/login" replace />
              )
            }
          >
            <Route
              path="/dashboard"
              element={<Dashboard onLogout={logout} />}
            />

            <Route path="/chat" element={<Chat onLogout={logout} />} />

            <Route path="/profile" element={<Profile onLogout={logout} />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Suspense>
    </>
  );
}
