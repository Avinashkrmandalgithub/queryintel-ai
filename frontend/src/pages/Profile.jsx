import { useEffect, useState } from "react";

import {
  CircleUserRound,
  ShieldCheck,
  Save,
  LoaderCircle,
  Mail,
  CalendarDays,
} from "lucide-react";

import { apiRequest } from "../services/api";

export default function Profile({ onLogout }) {
  const [user, setUser] = useState(null);
  const [name, setName] = useState("");

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    const controller = new AbortController();

    async function loadProfile() {
      try {
        const data = await apiRequest("/auth/me", {
          signal: controller.signal,
        });

        if (!controller.signal.aborted) {
          setUser(data);
          setName(data.name);
        }
      } catch (err) {
        if (controller.signal.aborted) return;

        if (err.status === 401) {
          onLogout();
          return;
        }

        setError(err.message);
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    loadProfile();

    return () => controller.abort();
  }, [onLogout]);

  async function saveProfile(event) {
    event.preventDefault();

    if (saving) return;

    setSaving(true);
    setError("");
    setSuccess("");

    try {
      const updated = await apiRequest("/auth/me", {
        method: "PATCH",
        body: JSON.stringify({
          name: name.trim(),
        }),
      });

      setUser(updated);
      setName(updated.name);

      setSuccess("Profile updated successfully.");
    } catch (err) {
      if (err.status === 401) {
        onLogout();
        return;
      }

      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  if (loading) {
    return (
      <div className="flex justify-center py-24">
        <LoaderCircle className="animate-spin text-teal-400" />
      </div>
    );
  }

  if (!user) {
    return (
      <p role="alert" className="text-red-400">
        {error || "Profile unavailable"}
      </p>
    );
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Account settings</h1>

        <p className="mt-2 text-sm text-slate-400">
          Manage your personal information.
        </p>
      </div>

      <section className="glass-panel rounded-2xl p-6">
        <div className="flex flex-wrap items-center gap-5">
          <div className="flex h-20 w-20 items-center justify-center rounded-2xl bg-teal-500/10">
            <CircleUserRound size={42} className="text-teal-400" />
          </div>

          <div className="min-w-0">
            <h2 className="wrap-break-word text-xl font-bold">{user.name}</h2>

            <p className="mt-1 wrap-break-word text-sm text-slate-400">
              {user.email}
            </p>

            <span className="mt-3 inline-flex items-center gap-2 rounded-full bg-teal-500/10 px-3 py-1 text-xs capitalize text-teal-400">
              <ShieldCheck size={14} />
              {user.role}
            </span>
          </div>
        </div>
      </section>

      <section className="glass-panel rounded-2xl p-6">
        <h2 className="mb-6 text-lg font-semibold">Personal information</h2>

        <form onSubmit={saveProfile} className="space-y-5">
          <label className="block text-sm">
            Full name
            <input
              value={name}
              onChange={(event) => setName(event.target.value)}
              minLength={2}
              maxLength={100}
              required
              className="mt-2 w-full rounded-xl border border-slate-700 bg-slate-950/50 p-3 outline-none focus:border-teal-400"
            />
          </label>

          <div>
            <p className="mb-2 flex items-center gap-2 text-sm">
              <Mail size={16} />
              Email address
            </p>

            <p className="wrap-break-word rounded-xl border border-slate-800 p-3 text-sm text-slate-400">
              {user.email}
            </p>
          </div>

          <div>
            <p className="mb-2 flex items-center gap-2 text-sm">
              <CalendarDays size={16} />
              Member since
            </p>

            <p className="text-sm text-slate-400">
              {new Date(user.created_at).toLocaleDateString("en-IN", {
                day: "numeric",
                month: "long",
                year: "numeric",
              })}
            </p>
          </div>

          {error && (
            <p role="alert" className="text-sm text-red-400">
              {error}
            </p>
          )}

          {success && (
            <p role="status" className="text-sm text-teal-400">
              {success}
            </p>
          )}

          <button
            type="submit"
            disabled={
              saving || name.trim().length < 2 || name.trim() === user.name
            }
            className="flex items-center gap-2 rounded-xl bg-teal-400 px-5 py-3 text-sm font-semibold text-slate-950"
          >
            {saving ? (
              <LoaderCircle size={18} className="animate-spin" />
            ) : (
              <Save size={18} />
            )}

            {saving ? "Saving..." : "Save changes"}
          </button>
        </form>
      </section>
    </div>
  );
}
