import { useState, useRef } from "react";
import { format } from "sql-formatter";

import {
  BrainCircuit,
  Copy,
  Check,
  ShieldCheck,
  Clock,
  Code2,
  AlertCircle,
  Download,
  LoaderCircle,
} from "lucide-react";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";
import { downloadReport } from "../services/api";

const COLORS = ["#2dd4bf", "#818cf8", "#38bdf8"];
function formatSQL(sql) {
  if (!sql) return "";

  try {
    return format(sql, {
      language: "postgresql",
      tabWidth: 2,
      keywordCase: "upper",
    });
  } catch {
    return sql;
  }
}

function displayValue(value) {
  if (value === null || value === undefined) return "—";

  if (typeof value === "object") {
    return JSON.stringify(value);
  }

  return String(value);
}

function isNumeric(value) {
  return (
    (typeof value === "number" ||
      (typeof value === "string" && value.trim() !== "")) &&
    Number.isFinite(Number(value))
  );
}

function ResultChart({ result }) {
  const { columns, rows, chart_type } = result;

  if (!rows?.length || !columns?.length) return null;

  const numericColumns = columns
    .map((name, index) => ({ name, index }))
    .filter(
      ({ name, index }) =>
        !/(^id$|_id$|sku)/i.test(name) &&
        rows.some((row) => isNumeric(row[index])) &&
        rows.every((row) => row[index] === null || isNumeric(row[index])),
    );

  const labelIndex = columns.findIndex(
    (_, index) => !numericColumns.some((item) => item.index === index),
  );

  if (chart_type === "metric" && rows.length === 1 && columns.length === 1) {
    return (
      <div className="rounded-2xl border border-teal-500/20 bg-teal-500/5 p-6">
        <p className="text-sm capitalize text-slate-400">
          {columns[0].replaceAll("_", " ")}
        </p>

        <h2 className="mt-3 wrap-break-word text-4xl font-bold text-teal-400">
          {displayValue(rows[0][0])}
        </h2>
      </div>
    );
  }

  if (
    !["bar", "line", "pie"].includes(chart_type) ||
    labelIndex === -1 ||
    numericColumns.length === 0
  ) {
    return null;
  }

  const series = numericColumns.slice(0, 3);

  const chartData = rows.map((row, index) => {
    const item = {
      label: displayValue(row[labelIndex]),
      index,
    };

    series.forEach((column, i) => {
      item[`value${i}`] =
        row[column.index] === null ? null : Number(row[column.index]);
    });

    return item;
  });

  const tooltipStyle = {
    backgroundColor: "#131d2e",
    border: "1px solid #334155",
    borderRadius: "12px",
  };

  return (
    <div className="h-80 w-full min-w-0 rounded-xl border border-slate-800 p-3">
      <ResponsiveContainer width="100%" height="100%">
        {chart_type === "pie" &&
        series.length === 1 &&
        chartData.every((item) => item.value0 >= 0) &&
        chartData.some((item) => item.value0 > 0) ? (
          <PieChart>
            <Pie
              data={chartData}
              dataKey="value0"
              nameKey="label"
              outerRadius="75%"
              fill="#2dd4bf"
              label
            />

            <Tooltip contentStyle={tooltipStyle} />
            <Legend />
          </PieChart>
        ) : chart_type === "line" ? (
          <LineChart data={chartData}>
            <CartesianGrid
              stroke="#263449"
              strokeDasharray="4 4"
              vertical={false}
            />

            <XAxis dataKey="label" stroke="#94a3b8" fontSize={11} />

            <YAxis stroke="#94a3b8" fontSize={11} />

            <Tooltip contentStyle={tooltipStyle} />
            <Legend />

            {series.map((column, i) => (
              <Line
                key={column.index}
                type="monotone"
                dataKey={`value${i}`}
                name={column.name}
                stroke={COLORS[i]}
                strokeWidth={2}
                dot={{ r: 3 }}
              />
            ))}
          </LineChart>
        ) : (
          <BarChart data={chartData}>
            <CartesianGrid
              stroke="#263449"
              strokeDasharray="4 4"
              vertical={false}
            />

            <XAxis dataKey="label" stroke="#94a3b8" fontSize={11} />

            <YAxis stroke="#94a3b8" fontSize={11} />

            <Tooltip contentStyle={tooltipStyle} />
            <Legend />

            {series.map((column, i) => (
              <Bar
                key={column.index}
                dataKey={`value${i}`}
                name={column.name}
                fill={COLORS[i]}
                radius={[5, 5, 0, 0]}
              />
            ))}
          </BarChart>
        )}
      </ResponsiveContainer>
    </div>
  );
}

export default function QueryResult({
  result,
  onResolve,
  disabled,
  sessionId,
  historyId,
  onLogout,
}) {
  const [copied, setCopied] = useState(false);
  const [copyError, setCopyError] = useState("");

  const [exportError, setExportError] = useState("");
  const [exporting, setExporting] = useState(false);

  const exportLockRef = useRef(false);

  async function downloadResults() {
    if (exportLockRef.current || disabled) return;

    exportLockRef.current = true;

    setExporting(true);
    setExportError("");

    try {
      await downloadReport(sessionId, historyId);
    } catch (err) {
      if (err.status === 401) {
        onLogout?.();
        return;
      }

      setExportError(err.message || "Unable to export report.");
    } finally {
      exportLockRef.current = false;
      setExporting(false);
    }
  }

  async function copySQL() {
    try {
      await navigator.clipboard.writeText(result.sql);
      setCopied(true);
      setCopyError("");
    } catch {
      setCopyError("Unable to copy SQL.");
    }
  }

  if (!result) return null;

  return (
    <div className="glass-panel min-w-0 space-y-5 rounded-2xl p-4 sm:p-5">
      <div className="flex items-center gap-2">
        <BrainCircuit size={23} className="text-teal-400" />

        <span className="text-sm font-semibold">QueryIntel AI</span>
      </div>

      {result.status === "clarification_required" ? (
        <div className="space-y-4">
          <p className="leading-relaxed text-slate-200">
            {result.clarification_question || result.explanation}
          </p>

          <div className="flex flex-wrap gap-2">
            {result.options?.map((option, index) => (
              <button
                key={`${option}-${index}`}
                disabled={disabled || !onResolve}
                onClick={() => onResolve?.(option)}
                className="rounded-xl border border-teal-500/30 bg-teal-500/5 px-4 py-2 text-sm capitalize text-teal-400 hover:bg-teal-500/15"
              >
                {option.replaceAll("_", " ")}
              </button>
            ))}
          </div>
        </div>
      ) : result.status === "unsupported" ? (
        <div className="flex items-start gap-3 text-amber-400">
          <AlertCircle size={20} className="shrink-0" />

          <p className="text-sm">{result.explanation}</p>
        </div>
      ) : (
        <>
          <p className="text-sm leading-relaxed text-slate-300">
            {result.explanation}
          </p>

          {result.executed && (
            <>
              <ResultChart result={result} />

              {result.rows?.length > 0 && (
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <span className="text-xs text-slate-400">
                    {result.row_count} records returned
                  </span>

                  <button
                    type="button"
                    onClick={downloadResults}
                    disabled={disabled || exporting || !sessionId || !historyId}
                    aria-busy={exporting}
                    className="flex items-center gap-2 rounded-xl border border-slate-700 px-4 py-2 text-xs text-teal-400 transition hover:bg-teal-500/10 disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    {exporting ? (
                      <LoaderCircle size={16} className="animate-spin" />
                    ) : (
                      <Download size={16} />
                    )}

                    {exporting ? "Exporting..." : "Export CSV"}
                  </button>

                  {exportError && (
                    <p role="alert" className="w-full text-xs text-red-400">
                      {exportError}
                    </p>
                  )}
                </div>
              )}

              {result.rows?.length > 0 ? (
                <div className="overflow-x-auto rounded-xl border border-slate-800">
                  <table className="w-full whitespace-nowrap text-left text-sm">
                    <thead className="bg-slate-800/70 text-slate-300">
                      <tr>
                        {result.columns.map((column, index) => (
                          <th key={index} className="px-4 py-3 font-medium">
                            {column.replaceAll("_", " ")}
                          </th>
                        ))}
                      </tr>
                    </thead>

                    <tbody>
                      {result.rows.map((row, rowIndex) => (
                        <tr
                          key={rowIndex}
                          className="border-t border-slate-800 hover:bg-slate-800/30"
                        >
                          {row.map((value, index) => (
                            <td
                              key={index}
                              className="px-4 py-3 text-slate-300"
                            >
                              {displayValue(value)}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <p className="text-sm text-slate-400">
                  No matching records found.
                </p>
              )}

              {result.truncated && (
                <p className="text-xs text-amber-400">
                  Result limited to 200 rows.
                </p>
              )}
            </>
          )}

          {result.sql && (
            <details className="rounded-xl border border-slate-800 bg-slate-950/50">
              <summary className="cursor-pointer p-4 text-sm text-slate-300">
                <Code2 size={18} className="mr-2 inline text-teal-400" />
                View generated SQL
              </summary>

              <div className="border-t border-slate-800 p-4">
                <div className="mb-3 flex justify-end">
                  <button
                    onClick={copySQL}
                    className="flex items-center gap-2 rounded-lg bg-slate-800 px-3 py-2 text-xs"
                  >
                    {copied ? <Check size={14} /> : <Copy size={14} />}

                    {copied ? "Copied" : "Copy SQL"}
                  </button>
                </div>

                {copyError && (
                  <p className="mb-2 text-xs text-red-400">{copyError}</p>
                )}

                <pre className="overflow-x-auto whitespace-pre-wrap wrap-break-word font-mono text-xs leading-7 text-teal-300">
                  <code>{formatSQL(result.sql)}</code>
                </pre>
              </div>
            </details>
          )}

          <div className="flex flex-wrap items-center gap-x-5 gap-y-2 border-t border-slate-800 pt-4 text-xs text-slate-400">
            {result.executed && (
              <span className="flex items-center gap-1 text-teal-400">
                <ShieldCheck size={15} />
                Executed
              </span>
            )}

            <span className="flex items-center gap-1">
              <Clock size={14} />
              {(
                (result.total_latency_ms || result.latency_ms || 0) / 1000
              ).toFixed(2)}
              s total
            </span>

            {result.executed && (
              <>
                <span>DB: {result.execution_time_ms} ms</span>

                <span>{result.row_count} rows</span>
              </>
            )}

            <span>
              {(result.input_tokens || 0) + (result.output_tokens || 0)} tokens
            </span>
          </div>
        </>
      )}
    </div>
  );
}
