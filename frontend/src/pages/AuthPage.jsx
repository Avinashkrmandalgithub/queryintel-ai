import { useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import {
  BrainCircuit,
  Eye,
  EyeOff,
  ShieldCheck,
  LoaderCircle,
} from "lucide-react";

import { apiRequest } from "../services/api";

export default function AuthPage({ mode = "login", onLogin }) {
  const isRegister = mode === "register";
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
  });

  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const requestLockRef = useRef(false);

  function handleChange(event) {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));

    setError("");
  }

  async function handleSubmit(event) {
    event.preventDefault();

    if (requestLockRef.current) return;

    requestLockRef.current = true;
    setLoading(true);
    setError("");

    try {
      if (isRegister) {
        await apiRequest("/auth/register", {
          method: "POST",
          body: JSON.stringify({
            name: form.name.trim(),
            email: form.email.trim(),
            password: form.password,
          }),
        });

        setForm({
          name: "",
          email: "",
          password: "",
        });

        navigate("/login", { replace: true });
        return;
      }

      // HttpOnly cookie-based authentication
      await apiRequest("/auth/browser-login", {
        method: "POST",
        body: JSON.stringify({
          email: form.email.trim(),
          password: form.password,
        }),
      });

      // Verify browser authentication
      await apiRequest("/auth/me");

      setForm((previous) => ({
        ...previous,
        password: "",
      }));

      onLogin();

      navigate("/dashboard", { replace: true });
    } catch (err) {
      setError(err.message || "Authentication failed.");
    } finally {
      requestLockRef.current = false;
      setLoading(false);
    }
  }

  const inputClass =
    "mt-2 w-full rounded-xl border border-slate-700 " +
    "bg-slate-950/80 px-4 py-3 outline-none " +
    "transition focus:border-teal-400";

  return (
    <main className="relative flex min-h-dvh items-center justify-center overflow-hidden p-5">
      {/* Background effects */}
      <div className="pointer-events-none absolute left-0 top-0 h-80 w-80 rounded-full bg-teal-500/10 blur-[120px]" />

      <div className="pointer-events-none absolute bottom-0 right-0 h-80 w-80 rounded-full bg-blue-600/10 blur-[120px]" />

      <section className="glass-panel relative w-full max-w-md rounded-3xl p-6 shadow-2xl sm:p-8">
        {/* Brand */}
        <div className="mb-8 flex items-center gap-3">
          <BrainCircuit size={38} className="text-teal-400" />

          <span className="text-xl font-bold">QueryIntel AI</span>
        </div>

        <h1 className="text-3xl font-bold tracking-tight">
          {isRegister ? "Create account" : "Welcome back"}
        </h1>

        <p className="mt-2 text-sm leading-relaxed text-slate-400">
          {isRegister
            ? "Start exploring your business data."
            : "Sign in to your intelligent analytics workspace."}
        </p>

        <form onSubmit={handleSubmit} className="mt-8 space-y-5">
          {/* Registration name */}
          {isRegister && (
            <label className="block text-sm">
              Full name
              <input
                type="text"
                name="name"
                value={form.name}
                onChange={handleChange}
                minLength={2}
                maxLength={100}
                autoComplete="name"
                placeholder="Enter your full name"
                disabled={loading}
                required
                className={inputClass}
              />
            </label>
          )}

          {/* Email */}
          <label className="block text-sm">
            Email address
            <input
              type="email"
              name="email"
              value={form.email}
              onChange={handleChange}
              autoComplete="email"
              placeholder="you@example.com"
              disabled={loading}
              required
              className={inputClass}
            />
          </label>

          {/* Password */}
          <label className="block text-sm">
            Password
            <div className="relative">
              <input
                type={showPassword ? "text" : "password"}
                name="password"
                value={form.password}
                onChange={handleChange}
                minLength={isRegister ? 12 : 1}
                maxLength={128}
                autoComplete={isRegister ? "new-password" : "current-password"}
                placeholder="Enter your password"
                disabled={loading}
                required
                className={`${inputClass} pr-12`}
              />

              <button
                type="button"
                aria-label={showPassword ? "Hide password" : "Show password"}
                aria-pressed={showPassword}
                onClick={() => setShowPassword((previous) => !previous)}
                className="absolute right-4 top-6 text-slate-400"
              >
                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>
            {isRegister && (
              <span className="mt-2 block text-xs text-slate-400">
                Use at least 12 characters.
              </span>
            )}
          </label>

          {/* Error message */}
          {error && (
            <div
              role="alert"
              className="rounded-xl border border-red-500/20 bg-red-500/10 p-3 text-sm text-red-400"
            >
              {error}
            </div>
          )}

          {/* Submit */}
          <button
            disabled={loading}
            type="submit"
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-teal-400 py-3.5 font-semibold text-slate-950 transition hover:bg-teal-300"
          >
            {loading && <LoaderCircle size={18} className="animate-spin" />}

            {loading
              ? isRegister
                ? "Creating account..."
                : "Signing in..."
              : isRegister
                ? "Create account"
                : "Sign in"}
          </button>
        </form>

        {/* Switch authentication mode */}
        <p className="mt-6 text-center text-sm text-slate-400">
          {isRegister ? "Already have an account? " : "Don't have an account? "}

          <Link
            to={isRegister ? "/login" : "/register"}
            className="font-medium text-teal-400 hover:underline"
          >
            {isRegister ? "Sign in" : "Create account"}
          </Link>
        </p>

        <div className="mt-8 flex items-center justify-center gap-2 border-t border-slate-800 pt-5 text-xs text-slate-500">
          <ShieldCheck size={16} />
          Secure analytics workspace
        </div>
      </section>
    </main>
  );
}
