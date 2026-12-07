function escapeCSV(value) {
  if (value === null || value === undefined) {
    return '""';
  }

  let text = typeof value === "object" ? JSON.stringify(value) : String(value);

  const plainNumber = /^[+-]?\d+(\.\d+)?$/.test(text);

  // Reduce spreadsheet formula injection risk
  if (!plainNumber && /^[\s]*[=+\-@＝＋－＠\t\r\n]/u.test(text)) {
    text = "'" + text;
  }

  return `"${text.replaceAll('"', '""')}"`;
}

export function exportCSV(columns, rows, filename = "queryintel-results.csv") {
  if (!Array.isArray(columns) || !columns.length) {
    throw new Error("No columns available for export.");
  }

  const content = [
    columns.map(escapeCSV).join(","),

    ...rows.map((row) => row.map(escapeCSV).join(",")),
  ].join("\r\n");

  // UTF-8 BOM improves Excel compatibility
  const blob = new Blob(["\uFEFF", content], {
    type: "text/csv;charset=utf-8;",
  });

  const url = URL.createObjectURL(blob);

  const link = document.createElement("a");

  link.href = url;
  link.download = filename;

  document.body.appendChild(link);
  link.click();
  link.remove();

  setTimeout(() => {
    URL.revokeObjectURL(url);
  }, 1000);
}
