export type SystemCheck = {
  name: string;
  status: string;
  detail: string;
};

export type SystemStatus = {
  api: {
    status: "ready" | "degraded" | "unavailable" | "unknown";
    message: string;
  };
  checks: SystemCheck[];
};

type ReadyResponse = {
  status?: string;
  checks?: Record<string, { status?: string; detail?: string }>;
};

const API_BASE_URL =
  process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function getSystemStatus(): Promise<SystemStatus> {
  try {
    const response = await fetch(`${API_BASE_URL}/ready`, { cache: "no-store" });
    const payload = (await response.json()) as ReadyResponse;

    return {
      api: {
        status: response.ok && payload.status === "ready" ? "ready" : "degraded",
        message: response.ok
          ? "API readiness endpoint responded."
          : `API returned HTTP ${response.status}.`
      },
      checks: normalizeChecks(payload.checks)
    };
  } catch (error) {
    return {
      api: {
        status: "unavailable",
        message: error instanceof Error ? error.message : "API readiness check failed."
      },
      checks: [
        {
          name: "API",
          status: "unavailable",
          detail: "The web app could not reach the API readiness endpoint."
        }
      ]
    };
  }
}

function normalizeChecks(checks: ReadyResponse["checks"]): SystemCheck[] {
  if (!checks) {
    return [
      {
        name: "Database",
        status: "unknown",
        detail: "No readiness details were returned."
      },
      {
        name: "Redis",
        status: "unknown",
        detail: "No readiness details were returned."
      },
      {
        name: "Worker",
        status: "unknown",
        detail: "Worker health is verified by the Compose smoke script."
      }
    ];
  }

  const normalized = Object.entries(checks).map(([name, check]) => ({
    name,
    status: check.status ?? "unknown",
    detail: check.detail ?? "No detail provided."
  }));

  normalized.push({
    name: "Worker",
    status: "compose",
    detail: "Worker liveness is checked through Docker Compose health checks."
  });

  return normalized;
}
