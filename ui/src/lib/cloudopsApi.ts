import { apiGet, apiPost, apiPut } from "@/lib/api";
import type {
  HealthResponse,
  PreferencesModel,
  RunResponse,
  RunSummary,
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
