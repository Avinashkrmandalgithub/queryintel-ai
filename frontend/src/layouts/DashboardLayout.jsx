import { useState } from "react";
import { NavLink, Outlet } from "react-router-dom";

import {
  BrainCircuit,
  LayoutDashboard,
  MessagesSquare,
  History,
  ShieldCheck,
  LogOut,
  Menu,
  X,
  CircleUserRound,
} from "lucide-react";

export default function DashboardLayout({ onLogout }) {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="flex min-h-screen">
      {sidebarOpen && (
        <button
          aria-label="Close sidebar"
          onClick={() => setSidebarOpen(false)}
          className="fixed inset-0 z-40 bg-black/60 md:hidden"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-64 shrink-0 flex-col border-r border-slate-800 bg-[#101725] p-5 transition-transform md:sticky md:top-0 md:h-screen md:translate-x-0 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <BrainCircuit size={32} className="text-teal-400" />

            <div>
              <h1 className="font-bold">QueryIntel AI</h1>

              <p className="text-[11px] text-slate-500">Analytics platform</p>
            </div>
          </div>

          <button
            aria-label="Close sidebar"
            onClick={() => setSidebarOpen(false)}
            className="md:hidden"
          >
            <X size={20} />
          </button>
        </div>

        <nav className="mt-12 space-y-2">
          <p className="mb-4 px-3 text-[11px] font-semibold tracking-widest text-slate-500">
            WORKSPACE
          </p>

          <NavLink
            to="/dashboard"
            onClick={() => setSidebarOpen(false)}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-xl px-4 py-3 text-sm transition ${
                isActive
                  ? "bg-teal-500/10 text-teal-400"
                  : "text-slate-400 hover:bg-slate-800"
              }`
            }
          >
            <LayoutDashboard size={19} />
            Overview
          </NavLink>

          <div className="flex items-center gap-3 rounded-xl px-4 py-3 text-sm text-slate-500">
            <MessagesSquare size={19} />
            AI Chat
            <span className="ml-auto text-[10px]">Soon</span>
          </div>

          <div className="flex items-center gap-3 rounded-xl px-4 py-3 text-sm text-slate-500">
            <History size={19} />
            History
            <span className="ml-auto text-[10px]">Soon</span>
          </div>
        </nav>

        <div className="mt-auto">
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
            onClick={onLogout}
            className="flex w-full items-center gap-3 rounded-xl px-4 py-3 text-sm text-slate-400 hover:bg-red-500/10 hover:text-red-400"
          >
            <LogOut size={19} />
            Sign out
          </button>
        </div>
      </aside>

      <div className="min-w-0 flex-1">
        <header className="sticky top-0 z-30 flex h-18 items-center justify-between border-b border-slate-800 bg-[#090e19]/90 px-5 backdrop-blur-xl md:px-8">
          <div className="flex items-center gap-4">
            <button
              aria-label="Open sidebar"
              aria-expanded={sidebarOpen}
              onClick={() => setSidebarOpen(true)}
              className="md:hidden"
            >
              <Menu size={24} />
            </button>

            <p className="text-sm text-slate-400">Workspace</p>
          </div>

          <div className="flex items-center gap-3">
            <div className="hidden items-center gap-2 rounded-full bg-teal-500/10 px-3 py-1.5 text-xs text-teal-400 sm:flex">
              <ShieldCheck size={14} />
              Analytics
            </div>

            <CircleUserRound size={28} className="text-slate-400" />
          </div>
        </header>

        <main className="mx-auto max-w-400 p-5 md:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
