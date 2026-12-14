export type WorkflowStatus =
  | "CLARIFICATION_REQUIRED"
  | "AWAITING_ARCHITECTURE_APPROVAL"
  | "AWAITING_DEPLOYMENT_APPROVAL"
  | "DEPLOYED_PLAN_ONLY"
  | "ABORTED";

export interface HealthResponse {
  status: string;
  environment: string;
  deployment_mode: string;
  allow_real_deploy: boolean;
  terraform_available: boolean;
  gemini_configured: boolean;
}

export interface ScenarioInfo {
  id: string;
  title: string;
  short_title: string;
  prompt: string;
  summary: string;
  accent: "amber" | "blue" | "purple";
}

export interface ClarifyingQuestion {
  field: string;
  question: string;
}

export interface InfraSpec {
  application: string | null;
  containerized: boolean | null;
  database: string | null;
  expected_users_per_day: number | null;
  budget_monthly_usd: number | null;
  security_level: string | null;
  availability: string | null;
}

export interface PipelineStepModel {
  id: string;
  label: string;
  status: "pending" | "active" | "complete" | "blocked" | "skipped";
  detail: string;
}

export interface CostEstimateModel {
  provider: string;
  compute: number;
  database: number;
  storage: number;
  network: number;
  total: number;
  source: string;
  within_budget: boolean | null;
}

export interface SecurityFindingModel {
  rule_id: string;
  severity: string;
  issue: string;
  remediation: string;
  repaired: boolean;
}

export interface ProviderComparisonItem {
  provider: string;
  services: string[];
  cost: CostEstimateModel;
  fit_score: number;
  security_score: number;
  sla: string;
  preference_bonus: number;
  total_score: number;
  rationale: string;
  recommended: boolean;
}

export interface ArchitectureRecommendationModel {
  provider: string;
  services: string[];
  total_score: number;
  monthly_cost_usd: number;
  decision_factors: string[];
  tradeoffs: string[];
  disclaimer: string;
}

export interface TopologyNode {
  id: string;
  label: string;
  kind: string;
  status: string;
}

export interface TopologyEdge {
  source: string;
  target: string;
}

export interface TopologyGraph {
  nodes: TopologyNode[];
  edges: TopologyEdge[];
}

export interface ImpactSummaryModel {
  resources_count: number;
  estimated_monthly_usd: number | null;
  risk_level: "Low" | "Medium" | "High" | "Open";
  simulated: boolean;
  source: string;
}

export interface ApprovalStateModel {
  architecture_approved: boolean;
  deployment_approved: boolean;
  aborted: boolean;
}

export interface TerraformFileModel {
  filename: string;
  content: string;
  url: string;
}

export interface TerraformStateModel {
  unlocked: boolean;
  status: "LOCKED_PENDING_APPROVAL" | "GENERATED" | "ABORTED";
  workspace: string | null;
  files: TerraformFileModel[];
}

export interface ValidationResultModel {
  status: string;
  simulated: boolean;
  message: string;
}

export interface RepairAttemptModel {
  number: number;
  error: string;
  proposed_diff: string;
  result: string;
  timestamp: string;
}

export interface DeploymentResultModel {
  status: string;
  simulated: boolean;
  message: string;
}

export interface MonitoringSummaryModel {
  simulated: boolean;
  cpu_percent: number;
  memory_percent: number;
  p95_latency_ms: number;
  error_rate_percent: number;
  recommendation: string;
  approval_required: boolean;
  optimization_applied: boolean;
  healthy_resources: number;
}

export interface HclCheckModel {
  name: string;
  status: "PASS" | "WARN" | "FAIL";
  detail: string;
}

export interface PlannedResourceModel {
  address: string;
  resource_type: string;
  action: string;
  status: string;
  endpoint: string;
  latency_ms: number;
}

export interface BuildStepModel {
  step: string;
  status: "PASS" | "SIMULATED" | "SKIPPED" | "FAIL";
  detail: string;
  timestamp: string;
}

export interface SandboxFileModel {
  filename: string;
  content: string;
}

export interface SandboxTerminalLineModel {
  command: string;
  output: string;
  exit_code: number;
  timestamp: string;
}

export type SandboxStreamEvent =
  | { type: "step"; id: string; status: "running" | "done" | "error"; label: string; timestamp: string }
  | { type: "terminal"; entry: SandboxTerminalLineModel; timestamp: string }
  | { type: "files"; workspace: string; app_title: string; files: SandboxFileModel[]; timestamp: string }
  | { type: "done"; run: RunResponse; timestamp: string }
  | { type: "error"; message: string; timestamp?: string };

export interface LiveHealthModel {
  alive: boolean;
  http_status: number | null;
  latency_ms: number | null;
  pid: number | null;
  url: string | null;
  checked_at: string;
  message: string;
  recent_logs: string[];
}

export interface SandboxAppModel {
  workspace: string;
  app_title: string;
  status: "STOPPED" | "BUILT" | "RUNNING" | "FAILED";
  port: number | null;
  pid: number | null;
  preview_url: string | null;
  files: SandboxFileModel[];
  terminal: SandboxTerminalLineModel[];
  tests_passed: boolean;
  live_health: LiveHealthModel | null;
}

export interface BuildVerificationModel {
  simulated: boolean;
  plan_summary: string;
  checks: HclCheckModel[];
  resources: PlannedResourceModel[];
  build_steps: BuildStepModel[];
}

export interface ChatMessageModel {
  id: string;
  author: string;
  role: "user" | "agent";
  message: string;
  timestamp: string;
}

export interface TimelineEventModel {
  id: string;
  category: "policy" | "repair" | "plan" | "approval" | "deploy";
  label: string;
  tone: "success" | "warning" | "danger" | "active";
  timestamp: string;
}

export interface LogEntryModel {
  id: string;
  timestamp: string;
  level: "INFO" | "WARN" | "ERROR" | "SUCCESS";
  message: string;
}

export interface StackOptionModel {
  language: string;
  framework: string;
  recommended_database: string | null;
  compute_model: string;
  best_cloud: string;
  fit_score: number;
  strengths: string[];
  tradeoffs: string[];
  reason: string;
  selected: boolean;
}

export interface StackRecommendationModel {
  workload_type: string;
  summary: string;
  options: StackOptionModel[];
}

export interface RunResponse {
  run_id: string;
  scenario_id: string | null;
  preferred_provider: string | null;
  environment: string;
  request: string;
  status: WorkflowStatus;
  intent_source: string;
  created_at: string;
  updated_at: string;
  spec: InfraSpec;
  missing_questions: ClarifyingQuestion[];
  stack_recommendation: StackRecommendationModel | null;
  pipeline_steps: PipelineStepModel[];
  provider_comparison: ProviderComparisonItem[];
  security_findings: SecurityFindingModel[];
  security_status: string;
  recommendation: ArchitectureRecommendationModel | null;
  topology: TopologyGraph;
  impact: ImpactSummaryModel;
  approvals: ApprovalStateModel;
  terraform: TerraformStateModel;
  validation: ValidationResultModel | null;
  build_verification: BuildVerificationModel | null;
  repair_attempts: RepairAttemptModel[];
  repair_diff_lines: string[];
  deployment: DeploymentResultModel | null;
  monitoring: MonitoringSummaryModel | null;
  sandbox_app: SandboxAppModel | null;
  chat_messages: ChatMessageModel[];
  timeline: TimelineEventModel[];
  logs: LogEntryModel[];
  simulated: boolean;
}

export interface RunSummary {
  run_id: string;
  scenario_id: string | null;
  environment: string;
  request: string;
  status: WorkflowStatus;
  selected_provider: string | null;
  estimated_cost_usd: number | null;
  created_at: string;
  updated_at: string;
}

export interface PreferencesModel {
  preferred_provider: string | null;
  default_environment: string;
  default_budget_usd: number | null;
}
