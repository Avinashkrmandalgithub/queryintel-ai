import { useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";

import {
  BrainCircuit,
  LayoutDashboard,
  MessagesSquare,
  ShieldCheck,
  LogOut,
  Menu,
  X,
  CircleUserRound,
  Sun,
  Moon,
  Settings,
} from "lucide-react";

const navigation = [
  {
    name: "Overview",
    path: "/dashboard",
    icon: LayoutDashboard,
  },
  {
    name: "AI Chat & History",
    path: "/chat",
    icon: MessagesSquare,
  },
  {
    name: "Settings",
    path: "/profile",
    icon: Settings,
  },
];

export default function DashboardLayout({
  onLogout,
  theme = "dark",
  onToggleTheme,
}) {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [signingOut, setSigningOut] = useState(false);

  const location = useLocation();

  const isChatPage = location.pathname === "/chat";

  const pageTitle = isChatPage
    ? "AI Analytics"
    : location.pathname === "/profile"
      ? "Account settings"
      : "Overview";

  async function handleLogout() {
    if (signingOut) return;

    setSigningOut(true);

    try {
      await onLogout();
    } finally {
      setSigningOut(false);
    }
  }

  return (
    <div className="flex h-dvh overflow-hidden bg-[#090e19]">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <button
          type="button"
          aria-label="Close sidebar"
          onClick={() => setSidebarOpen(false)}
          className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm md:hidden"
        />
      )}

      {/* Main application sidebar */}
      <aside
        id="workspace-sidebar"
        className={`fixed inset-y-0 left-0 z-50 flex h-dvh w-60 shrink-0 flex-col overflow-y-auto border-r border-slate-800 bg-[#101725] p-5 transition-transform duration-300 md:visible md:static md:translate-x-0 ${
          sidebarOpen ? "visible translate-x-0" : "invisible -translate-x-full"
        }`}
      >
        {/* Brand */}
        <div className="flex items-center justify-between">
          <NavLink
            to="/dashboard"
            onClick={() => setSidebarOpen(false)}
            className="flex min-w-0 items-center gap-3"
          >
            <BrainCircuit size={32} className="shrink-0 text-teal-400" />

            <div className="min-w-0">
              <h1 className="font-bold tracking-tight">QueryIntel AI</h1>

              <p className="text-[11px] text-slate-500">Analytics platform</p>
            </div>
          </NavLink>

          <button
            type="button"
            aria-label="Close sidebar"
            onClick={() => setSidebarOpen(false)}
            className="rounded-lg p-2 hover:bg-slate-800 md:hidden"
          >
            <X size={20} />
          </button>
        </div>

        {/* Navigation */}
        <nav aria-label="Workspace navigation" className="mt-12 space-y-2">
          <p className="mb-4 px-3 text-[11px] font-semibold tracking-widest text-slate-500">
            WORKSPACE
          </p>

          {navigation.map(({ name, path, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              end
              onClick={() => setSidebarOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-4 py-3 text-sm transition-all duration-200 ${
                  isActive
                    ? "bg-teal-500/10 font-medium text-teal-400"
                    : "text-slate-400 hover:bg-slate-800/70 hover:text-slate-100"
                }`
              }
            >
              <Icon size={19} className="shrink-0" />

              {name}
            </NavLink>
          ))}
        </nav>

        {/* Sidebar footer */}
        <div className="mt-auto pt-6">
          <div className="mb-5 rounded-xl border border-teal-500/15 bg-teal-500/5 p-4">
            <div className="flex items-center gap-2 text-sm text-teal-400">
              <ShieldCheck size={18} />
              Secure workspace
            </div>

            <p className="mt-2 text-xs leading-relaxed text-slate-500">
              Restricted read-only analytics access.
            </p>
          </div>

          <button
            type="button"
            onClick={handleLogout}
            disabled={signingOut}
            className="flex w-full items-center gap-3 rounded-xl px-4 py-3 text-sm text-slate-400 transition hover:bg-red-500/10 hover:text-red-400"
          >
            <LogOut size={19} />

            {signingOut ? "Signing out..." : "Sign out"}
          </button>
        </div>
      </aside>

      {/* Main application */}
      <div className="flex min-h-0 min-w-0 flex-1 flex-col">
        {/* Fixed application header */}
        <header className="z-30 flex h-16 shrink-0 items-center justify-between gap-3 border-b border-slate-800 bg-[#090e19]/90 px-4 backdrop-blur-xl md:px-6">
          <div className="flex min-w-0 items-center gap-3 sm:gap-4">
            <button
              type="button"
              aria-label="Open sidebar"
              aria-expanded={sidebarOpen}
              aria-controls="workspace-sidebar"
              onClick={() => setSidebarOpen(true)}
              className="shrink-0 rounded-lg p-1 md:hidden"
            >
              <Menu size={24} />
            </button>

            {/* Breadcrumb */}
            <div className="flex min-w-0 items-center gap-2 text-sm">
              <span className="hidden shrink-0 text-slate-500 sm:inline">
                Workspace /
              </span>

              <span className="truncate font-medium text-slate-200">
                {pageTitle}
              </span>
            </div>
          </div>

          {/* Header controls */}
          <div className="flex shrink-0 items-center gap-2 sm:gap-3">
            <div className="hidden items-center gap-2 rounded-full bg-teal-500/10 px-3 py-1.5 text-xs text-teal-400 lg:flex">
              <ShieldCheck size={14} />
              Analytics
            </div>

            {/* Theme toggle */}
            <button
              type="button"
              onClick={onToggleTheme}
              title={
                theme === "dark"
                  ? "Switch to light theme"
                  : "Switch to dark theme"
              }
              aria-label={
                theme === "dark"
                  ? "Switch to light theme"
                  : "Switch to dark theme"
              }
              className="flex h-10 w-10 items-center justify-center rounded-xl border border-slate-800 text-slate-400 transition hover:border-teal-500/30 hover:bg-slate-800 hover:text-teal-400"
            >
              {theme === "dark" ? <Sun size={20} /> : <Moon size={20} />}
            </button>

            {/* Profile navigation */}
            <NavLink
              to="/profile"
              title="Account settings"
              aria-label="Account settings"
              className={({ isActive }) =>
                `flex h-10 w-10 items-center justify-center rounded-xl transition ${
                  isActive
                    ? "bg-teal-500/10 text-teal-400"
                    : "text-slate-400 hover:bg-slate-800 hover:text-teal-400"
                }`
              }
            >
              <CircleUserRound size={26} />
            </NavLink>
          </div>
        </header>

        {/* Route content */}
        <main
          className={`min-h-0 min-w-0 flex-1 ${
            isChatPage
              ? "flex flex-col overflow-hidden p-3 sm:p-5"
              : "overflow-y-auto overscroll-contain p-5 md:p-8"
          }`}
        >
          <Outlet />
        </main>
      </div>
    </div>
  );
}
