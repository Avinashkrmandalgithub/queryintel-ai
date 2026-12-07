import { useEffect, useState } from "react";

import {
  IndianRupee,
  TrendingUp,
  ShoppingCart,
  Users,
  RefreshCw,
  LoaderCircle,
  AlertCircle,
} from "lucide-react";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  AreaChart,
  Area,
} from "recharts";

import MetricCard from "../components/MetricCard";

import { formatCurrency, formatNumber } from "../utils/formatters";

import { apiRequest } from "../services/api";

export default function Dashboard({ token, onLogout }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refresh, setRefresh] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    async function loadDashboard() {
      setLoading(true);
      setError("");

      try {
        const response = await apiRequest(
          "/dashboard/overview",
          { signal: controller.signal },
          token,
        );

        if (!controller.signal.aborted) {
          setData(response);
        }
      } catch (err) {
        if (controller.signal.aborted) return;

        if (err.status === 401) {
          onLogout();
          return;
        }

        setError(err.message || "Unable to load dashboard");
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    loadDashboard();

    return () => controller.abort();
  }, [token, refresh, onLogout]);

  if (loading && !data) {
    return (
      <div className="flex min-h-[60vh] flex-col items-center justify-center gap-4">
        <LoaderCircle size={36} className="animate-spin text-teal-400" />
        <p className="text-sm text-slate-400">Loading business analytics...</p>
      </div>
    );
  }

  if (error && !data) {
    return (
      <div className="glass-panel rounded-2xl p-8 text-center">
        <AlertCircle size={32} className="mx-auto mb-4 text-red-400" />
        <p className="text-red-400">{error}</p>

        <button
          onClick={() => setRefresh((value) => value + 1)}
          className="mt-5 rounded-xl bg-teal-400 px-5 py-2 text-slate-950"
        >
          Retry
        </button>
      </div>
    );
  }

  if (!data) return null;

  const summary = data.summary;

  const metrics = [
    {
      title: "Total revenue",
      value: formatCurrency(summary.total_revenue),
      icon: IndianRupee,
      description: "Completed order revenue",
    },
    {
      title: "Gross profit",
      value: formatCurrency(summary.gross_profit),
      icon: TrendingUp,
      description: "Revenue minus cost of goods",
    },
    {
      title: "Total orders",
      value: formatNumber(summary.total_orders),
      icon: ShoppingCart,
      description: "Orders across all statuses",
    },
    {
      title: "Active customers",
      value: formatNumber(summary.active_customers),
      icon: Users,
      description: "Customers with completed orders",
    },
  ];

  const products = data.top_products.map((product) => ({
    ...product,
    revenue: Number(product.revenue),
  }));

  const trends = data.revenue_trends.map((item) => ({
    ...item,
    revenue: Number(item.revenue),
    gross_profit: Number(item.gross_profit),
  }));

  const tooltipStyle = {
    backgroundColor: "#131d2e",
    border: "1px solid #334155",
    borderRadius: "12px",
    color: "#f1f5f9",
  };

  return (
    <div className="space-y-7">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="mb-2 text-xs font-medium uppercase tracking-widest text-teal-400">
            Business Intelligence
          </p>

          <h1 className="text-2xl font-bold sm:text-3xl">Analytics overview</h1>

          <p className="mt-2 text-sm text-slate-400">
            Business performance across all available dates.
          </p>
        </div>

        <button
          disabled={loading}
          onClick={() => setRefresh((value) => value + 1)}
          className="glass-panel flex items-center gap-2 rounded-xl px-4 py-3 text-sm hover:border-teal-500/40"
        >
          <RefreshCw size={17} className={loading ? "animate-spin" : ""} />
          Refresh
        </button>
      </div>

      {error && (
        <p role="alert" className="text-sm text-red-400">
          {error}
        </p>
      )}

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {metrics.map((metric) => (
          <MetricCard key={metric.title} {...metric} />
        ))}
      </section>

      <section className="grid grid-cols-1 gap-5 xl:grid-cols-2">
        <article className="glass-panel min-w-0 rounded-2xl p-5">
          <h2 className="text-lg font-semibold">Revenue trends</h2>

          <p className="mt-1 text-xs text-slate-400">
            Latest 12 months containing sales
          </p>

          <div className="mt-6 h-70 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trends}>
                <defs>
                  <linearGradient
                    id="revenueGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop offset="5%" stopColor="#2dd4bf" stopOpacity={0.35} />
                    <stop offset="95%" stopColor="#2dd4bf" stopOpacity={0} />
                  </linearGradient>
                </defs>

                <CartesianGrid
                  stroke="#263449"
                  strokeDasharray="4 4"
                  vertical={false}
                />

                <XAxis dataKey="month" stroke="#94a3b8" fontSize={11} />

                <YAxis
                  stroke="#94a3b8"
                  fontSize={11}
                  tickFormatter={(value) =>
                    new Intl.NumberFormat("en-IN", {
                      notation: "compact",
                    }).format(value)
                  }
                />

                <Tooltip
                  contentStyle={tooltipStyle}
                  formatter={(value) => formatCurrency(value)}
                />

                <Area
                  type="monotone"
                  dataKey="revenue"
                  name="Revenue"
                  stroke="#2dd4bf"
                  strokeWidth={2}
                  fill="url(#revenueGradient)"
                  dot={{ r: 4 }}
                />

                <Area
                  type="monotone"
                  dataKey="gross_profit"
                  name="Gross profit"
                  stroke="#818cf8"
                  fill="transparent"
                  strokeWidth={2}
                  dot={{ r: 4 }}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </article>

        <article className="glass-panel min-w-0 rounded-2xl p-5">
          <h2 className="text-lg font-semibold">Top performing products</h2>

          <p className="mt-1 text-xs text-slate-400">Ranked by total revenue</p>

          <div className="mt-6 h-70 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={products} layout="vertical">
                <CartesianGrid
                  stroke="#263449"
                  strokeDasharray="4 4"
                  horizontal={false}
                />

                <XAxis
                  type="number"
                  stroke="#94a3b8"
                  fontSize={11}
                  tickFormatter={(value) =>
                    new Intl.NumberFormat("en-IN", {
                      notation: "compact",
                    }).format(value)
                  }
                />

                <YAxis
                  type="category"
                  dataKey="product_name"
                  stroke="#94a3b8"
                  fontSize={11}
                  width={85}
                />

                <Tooltip
                  contentStyle={tooltipStyle}
                  formatter={(value) => formatCurrency(value)}
                />

                <Bar
                  dataKey="revenue"
                  name="Revenue"
                  fill="#2dd4bf"
                  radius={[0, 6, 6, 0]}
                  barSize={28}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>
      </section>

      <section className="glass-panel rounded-2xl p-5">
        <h2 className="mb-5 text-lg font-semibold">Business summary</h2>

        <div className="grid gap-5 sm:grid-cols-3">
          {[
            ["Completed orders", formatNumber(summary.completed_orders)],
            [
              "Average order value",
              formatCurrency(summary.average_order_value),
            ],
            ["Units sold", formatNumber(summary.units_sold)],
          ].map(([label, value]) => (
            <div
              key={label}
              className="rounded-xl border border-slate-800 bg-slate-950/30 p-5"
            >
              <p className="text-sm text-slate-400">{label}</p>

              <p className="mt-3 text-xl font-semibold">{value}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
