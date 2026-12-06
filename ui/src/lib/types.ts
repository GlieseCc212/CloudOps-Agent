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
  recommendation: string;
  approval_required: boolean;
  healthy_resources: number;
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

export interface RunResponse {
  run_id: string;
  scenario_id: string | null;
  environment: string;
  request: string;
  status: WorkflowStatus;
  intent_source: string;
  created_at: string;
  updated_at: string;
  spec: InfraSpec;
  missing_questions: ClarifyingQuestion[];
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
  repair_attempts: RepairAttemptModel[];
  repair_diff_lines: string[];
  deployment: DeploymentResultModel | null;
  monitoring: MonitoringSummaryModel | null;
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
