export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

export async function apiRequest(path, options = {}, token = null) {
  const headers = new Headers(options.headers);

  headers.set("Accept", "application/json");
  headers.set("X-QueryIntel-Client", "browser");

  if (options.body) {
    headers.set("Content-Type", "application/json");
  }

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`/api/v1${path}`, {
    ...options,
    headers,
    credentials: "same-origin",
    cache: "no-store",
  });

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    throw new ApiError(
      typeof data?.detail === "string"
        ? data.detail
        : "Request failed. Please check your input.",
      response.status,
    );
  }

  return data;
}


export async function downloadReport(sessionId, historyId) {
  if (!sessionId || !historyId) {
    throw new Error("Report information is missing.");
  }

  const response = await fetch(
    `/api/v1/reports/${encodeURIComponent(sessionId)}/${encodeURIComponent(historyId)}/export`,
    {
      method: "POST",
      headers: {
        Accept: "text/csv",
        "X-QueryIntel-Client": "browser",
      },
      credentials: "same-origin",
      cache: "no-store",
    },
  );

  if (!response.ok) {
    const data = await response.json().catch(() => null);

    throw new ApiError(
      typeof data?.detail === "string"
        ? data.detail
        : "Unable to download report.",
      response.status,
    );
  }

  const contentType =
    response.headers.get("Content-Type") || "";

  if (!contentType.includes("text/csv")) {
    throw new Error("Invalid report response.");
  }

  const blob = await response.blob();

  const url = URL.createObjectURL(blob);

  const link = document.createElement("a");

  link.href = url;
  link.download = `queryintel-${historyId}.csv`;

  document.body.appendChild(link);

  try {
    link.click();
  } finally {
    link.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
}
