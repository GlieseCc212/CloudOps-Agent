import { ApiError, apiGet, apiPost, apiPut } from "@/lib/api";
import type {
  HealthResponse,
  LiveHealthModel,
  PreferencesModel,
  RunResponse,
  RunSummary,
  SandboxStreamEvent,
  ScenarioInfo,
} from "@/lib/types";

export const fetchHealth = () => apiGet<HealthResponse>("/health");

export const fetchScenarios = () => apiGet<ScenarioInfo[]>("/scenarios");

export const fetchRuns = () => apiGet<RunSummary[]>("/runs");

export const fetchRun = (runId: string) => apiGet<RunResponse>(`/runs/${runId}`);

export const createRun = (payload: {
  request: string;
  scenario_id?: string | null;
  environment?: string;
  budget_override?: number | null;
}) => apiPost<RunResponse>("/runs", payload);

export const clarifyRun = (
  runId: string,
  payload: { answers: Record<string, string | number | boolean>; reply?: string }
) => apiPost<RunResponse>(`/runs/${runId}/clarify`, payload);

export const modifyRun = (runId: string, instruction: string) =>
  apiPost<RunResponse>(`/runs/${runId}/modify`, { instruction });

export const chatRun = (runId: string, message: string) =>
  apiPost<RunResponse>(`/runs/${runId}/chat`, { message });

export const selectStack = (
  runId: string,
  payload: {
    application: string;
    database?: string | null;
    containerized?: boolean | null;
    preferred_provider?: string | null;
  }
) => apiPost<RunResponse>(`/runs/${runId}/select-stack`, payload);

export const applyOptimization = (runId: string) =>
  apiPost<RunResponse>(`/runs/${runId}/apply-optimization`);

export const terraformZipUrl = (runId: string) => `/api/runs/${runId}/terraform.zip`;

export const buildSandboxApp = (runId: string) =>
  apiPost<RunResponse>(`/runs/${runId}/sandbox/build`);

export const modifySandboxApp = (runId: string, instruction: string) =>
  apiPost<RunResponse>(`/runs/${runId}/sandbox/modify`, { instruction });

async function readSseRunStream(
  path: string,
  body: unknown,
  onEvent: (event: SandboxStreamEvent) => void
): Promise<RunResponse> {
  const res = await fetch(`/api${path}`, {
    method: "POST",
    headers: body === undefined ? undefined : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!res.ok) {
    const errBody = await res.json().catch(() => null);
    throw new ApiError(res.status, errBody);
  }
  const reader = res.body?.getReader();
  if (!reader) {
    throw new Error("Streaming not supported by browser response.");
  }
  const decoder = new TextDecoder();
  let buffer = "";
  let finalRun: RunResponse | null = null;

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const frames = buffer.split("\n\n");
    buffer = frames.pop() ?? "";
    for (const frame of frames) {
      for (const line of frame.split("\n")) {
        if (!line.startsWith("data: ")) continue;
        const parsed = JSON.parse(line.slice(6)) as SandboxStreamEvent;
        onEvent(parsed);
        if (parsed.type === "error") {
          throw new Error(parsed.message || "Sandbox stream error");
        }
        if (parsed.type === "done") {
          finalRun = parsed.run;
        }
      }
    }
  }
  if (!finalRun) {
    throw new Error("Sandbox build stream ended without final state.");
  }
  return finalRun;
}

export const streamSandboxBuild = (runId: string, onEvent: (event: SandboxStreamEvent) => void) =>
  readSseRunStream(`/runs/${runId}/sandbox/build-stream`, undefined, onEvent);

export const streamSandboxModify = (
  runId: string,
  instruction: string,
  onEvent: (event: SandboxStreamEvent) => void
) => readSseRunStream(`/runs/${runId}/sandbox/modify-stream`, { instruction }, onEvent);

export const startSandboxApp = (runId: string) =>
  apiPost<RunResponse>(`/runs/${runId}/sandbox/start`);

export const stopSandboxApp = (runId: string) =>
  apiPost<RunResponse>(`/runs/${runId}/sandbox/stop`);

export const fetchLiveHealth = (runId: string) =>
  apiGet<LiveHealthModel>(`/runs/${runId}/live-health`);

export const approveArchitecture = (runId: string) =>
  apiPost<RunResponse>(`/runs/${runId}/approve-architecture`);

export const approveDeployment = (runId: string) =>
  apiPost<RunResponse>(`/runs/${runId}/approve-deployment`);

export const abortRun = (runId: string, reason?: string) =>
  apiPost<RunResponse>(`/runs/${runId}/abort`, reason ? { reason } : {});

export const resetRun = (runId: string) => apiPost<RunResponse>(`/runs/${runId}/reset`);

export const fetchPreferences = () => apiGet<PreferencesModel>("/preferences");

export const updatePreferences = (prefs: PreferencesModel) =>
  apiPut<PreferencesModel>("/preferences", prefs);
