import { useEffect, useMemo, useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  Bot,
  Check,
  CheckCircle2,
  ChevronDown,
  Circle,
  Cloud,
  Database,
  GitCompareArrows,
  Globe2,
  HelpCircle,
  Layers3,
  LockKeyhole,
  Maximize2,
  Menu,
  Network,
  Play,
  RotateCcw,
  ScrollText,
  Search,
  Server,
  Settings,
  ShieldCheck,
  Terminal,
  XCircle,
  Zap,
} from "lucide-react";

import { ApiError } from "@/lib/api";
import {
  abortRun,
  approveArchitecture,
  approveDeployment,
  clarifyRun,
  createRun,
  fetchHealth,
  fetchPreferences,
  fetchRun,
  fetchRuns,
  fetchScenarios,
  modifyRun,
  resetRun,
  updatePreferences,
} from "@/lib/cloudopsApi";
import type {
  PipelineStepModel,
  PreferencesModel,
  RunResponse,
  ScenarioInfo,
  TopologyNode as TopologyNodeModel,
} from "@/lib/types";
import { Button } from "@/components/ui/button";
import { Toaster } from "@/components/ui/sonner";

type NavSection = "dashboard" | "history" | "topology" | "audit" | "settings";
type CenterUpperTab = "topology" | "visual";
type CenterLowerTab = "validation" | "comparison" | "security" | "terraform";
type AuditSubTab = "timeline" | "repair" | "monitoring";

const DEFAULT_PIPELINE_STEPS: PipelineStepModel[] = [
  { id: "intent", label: "Intent & Spec", status: "pending", detail: "Ready" },
  { id: "comparison", label: "Cloud & Cost/Sec", status: "pending", detail: "Pending" },
  { id: "recommendation", label: "Architecture", status: "pending", detail: "Pending" },
  { id: "approval", label: "Human Approval", status: "pending", detail: "Locked" },
  { id: "terraform", label: "IaC & Validation", status: "pending", detail: "Locked" },
  { id: "deploy", label: "Deploy & Verify", status: "pending", detail: "Locked" },
];

const ENVIRONMENTS = ["stg-env-west", "dev-env-east", "prod-plan-only"];

function extractErrorMessage(err: unknown): string {
  if (err instanceof ApiError) {
    const body = err.body as { detail?: unknown } | null;
    if (body && typeof body.detail === "string") return body.detail;
    if (body && Array.isArray(body.detail) && body.detail[0]?.msg) {
      return String(body.detail[0].msg);
    }
    return `API error (${err.status})`;
  }
  return err instanceof Error ? err.message : "Request failed";
}

function statusTone(status: string): "success" | "warning" | "danger" | "muted" {
  const s = status.toLowerCase();
  if (
    s === "healthy" ||
    s === "validated" ||
    s === "plan-only" ||
    s === "deployed_plan_only" ||
    s === "complete" ||
    s === "success" ||
    s === "ready" ||
    s === "repaired"
  ) {
    return "success";
  }
  if (
    s === "unapproved" ||
    s === "awaiting_architecture_approval" ||
    s === "awaiting_deployment_approval" ||
    s === "clarification_required" ||
    s === "warning" ||
    s === "active" ||
    s === "skipped"
  ) {
    return "warning";
  }
  if (s === "aborted" || s === "quarantined" || s === "blocked" || s === "danger" || s === "critical" || s === "high") {
    return "danger";
  }
  return "muted";
}

function StatusPill({ status, label, testId }: { status: string; label?: string; testId: string }) {
  return (
    <span data-testid={testId} className={`status-pill status-${statusTone(status)}`}>
      <span className="status-dot" aria-hidden="true" />
      {label ?? status}
    </span>
  );
}

function PanelTitle({
  icon: Icon,
  children,
  meta,
  testId,
}: {
  icon: typeof Activity;
  children: string;
  meta?: string;
  testId: string;
}) {
  return (
    <div className="panel-heading" data-testid={testId}>
      <div className="panel-heading-title" data-testid={`${testId}-title`}>
        <Icon size={14} strokeWidth={1.8} />
        <span>{children}</span>
      </div>
      {meta ? (
        <span data-testid={`${testId}-meta`} className="panel-meta">
          {meta}
        </span>
      ) : null}
    </div>
  );
}

function PipelineStepper({ steps }: { steps: PipelineStepModel[] }) {
  return (
    <div className="pipeline-stepper" data-testid="pipeline-stepper">
      {steps.map((step) => {
        const complete = step.status === "complete";
        const active = step.status === "active";
        const blocked = step.status === "blocked";
        return (
          <div
            className={`pipeline-step ${complete ? "is-complete" : ""} ${active ? "is-active" : ""} ${blocked ? "is-blocked" : ""}`}
            key={step.id}
            data-testid={`pipeline-step-${step.id}`}
          >
            <div className="pipeline-step-icon" data-testid={`pipeline-step-${step.id}-icon`}>
              {blocked ? (
                <XCircle size={14} />
              ) : complete ? (
                <Check size={13} />
              ) : active ? (
                <span className="step-spinner" />
              ) : (
                <Circle size={12} />
              )}
            </div>
            <div className="pipeline-step-copy">
              <strong data-testid={`pipeline-step-${step.id}-label`}>{step.label}</strong>
              <span data-testid={`pipeline-step-${step.id}-detail`}>{step.detail}</span>
            </div>
          </div>
        );
      })}
    </div>
  );
}

function nodeIcon(kind: string) {
  switch (kind) {
    case "ingress":
      return Globe2;
    case "load_balancer":
      return Layers3;
    case "compute":
      return Server;
    case "database":
      return Database;
    case "storage":
      return Cloud;
    case "security":
      return LockKeyhole;
    default:
      return Cloud;
  }
}

function nodeSlotClass(node: TopologyNodeModel): string {
  switch (node.id) {
    case "internet":
      return "node-gateway";
    case "alb":
      return "node-alb";
    case "app":
      return "node-ecs";
    case "database":
      return "node-rds";
    case "storage":
      return "node-s3";
    case "iam":
      return "topology-node-iam node-iam";
    default:
      return "node-ecs";
  }
}

function TopologyMap({ run, zoom }: { run: RunResponse | null; zoom: number }) {
  if (!run || run.topology.nodes.length === 0) {
    return (
      <div className="topology-map flex items-center justify-center text-slate-500 text-xs" data-testid="topology-map-empty">
        Submit a prompt or run a demo scenario to generate provider topology.
      </div>
    );
  }

  const hasDatabase = run.topology.nodes.some((n) => n.id === "database");

  return (
    <div className="topology-map" data-testid="topology-map">
      <div
        className="w-full h-full relative transition-transform duration-150"
        style={{ transform: `scale(${zoom})`, transformOrigin: "center center" }}
      >
        <svg className="topology-lines" viewBox="0 0 640 335" preserveAspectRatio="none" aria-hidden="true">
          <path d="M320 64 V104 M320 140 V174 M320 212 V242 M320 272 H480" />
          {hasDatabase ? <path d="M320 272 H170 M170 272 V302" /> : null}
          <path d="M480 272 V302" />
          <circle cx="320" cy="104" r="3" />
          <circle cx="320" cy="174" r="3" />
          <circle cx="320" cy="242" r="3" />
        </svg>
        <div className="topology-boundary boundary-internet" data-testid="topology-internet-boundary">
          <span>{run.recommendation ? `${run.recommendation.provider} Edge` : "Internet edge"}</span>
        </div>
        <div className="topology-boundary boundary-network" data-testid="topology-network-boundary">
          <span>Private Network Boundary · {run.environment}</span>
        </div>
        {run.topology.nodes.map((node) => {
          const Icon = nodeIcon(node.kind);
          return (
            <div key={node.id} className={`topology-node ${nodeSlotClass(node)}`} data-testid={`topology-node-${node.id}`}>
              <div className="topology-node-icon">
                <Icon size={15} />
              </div>
              <div className="topology-node-copy">
                <strong data-testid={`topology-node-${node.id}-label`}>{node.label}</strong>
                <span data-testid={`topology-node-${node.id}-type`}>{node.kind}</span>
              </div>
              <StatusPill status={node.status} testId={`topology-node-${node.id}-status`} />
            </div>
          );
        })}
      </div>
    </div>
  );
}

function LowerAnalysisPanel({
  run,
  activeTab,
  onClarify,
  isBusy,
}: {
  run: RunResponse | null;
  activeTab: CenterLowerTab;
  onClarify: (answers: Record<string, string>) => void;
  isBusy: boolean;
}) {
  const [clarifyInputs, setClarifyInputs] = useState<Record<string, string>>({});
  const [selectedTfFile, setSelectedTfFile] = useState<string>("main.tf");

  useEffect(() => {
    setClarifyInputs({});
  }, [run?.run_id, run?.missing_questions.length]);

  useEffect(() => {
    if (run?.terraform.files.length) {
      setSelectedTfFile((prev) =>
        run.terraform.files.some((f) => f.filename === prev) ? prev : run.terraform.files[0].filename
      );
    }
  }, [run?.terraform.files]);

  if (!run) {
    return (
      <div className="diff-panel p-4 text-slate-400 text-xs" data-testid="analysis-empty-panel">
        No active analysis. Use the prompt box on the left or select a demo scenario below to start the workflow.
      </div>
    );
  }

  if (activeTab === "comparison") {
    return (
      <div className="scoring-panel subpanel-scroll" data-testid="multi-cloud-scoring-panel">
        {run.recommendation ? (
          <div className="score-summary" data-testid="multi-cloud-score-summary">
            <div>
              <span>Recommended Target</span>
              <strong>{run.recommendation.provider}</strong>
            </div>
            <div className="score-number">
              <strong>{run.recommendation.total_score}</strong>
              <span>/ 100</span>
            </div>
          </div>
        ) : (
          <div className="p-3 text-xs text-amber-300">Provider comparison awaits completed specification.</div>
        )}
        {run.provider_comparison.length > 0 ? (
          <div className="score-table" data-testid="multi-cloud-score-table">
            <div className="score-row score-head">
              <span>Provider</span>
              <span>Est. / mo</span>
              <span>Fit / Sec</span>
              <span>Score</span>
            </div>
            {run.provider_comparison.map((item) => (
              <div
                key={item.provider}
                className={`score-row ${item.recommended ? "score-winner" : ""}`}
                data-testid={`comparison-row-${item.provider.toLowerCase()}`}
              >
                <span>
                  <Cloud size={12} /> {item.provider} {item.recommended ? "★" : ""}
                </span>
                <span>
                  ${item.cost.total.toFixed(2)}
                  {item.cost.within_budget === false ? " (!)" : ""}
                </span>
                <span>
                  {item.fit_score} / {item.security_score}
                </span>
                <span>{item.total_score}</span>
              </div>
            ))}
          </div>
        ) : null}
        {run.recommendation ? (
          <div className="score-note flex-col gap-1" data-testid="multi-cloud-score-note">
            <div className="flex items-center gap-1.5 text-emerald-300">
              <ShieldCheck size={13} />
              <span>{run.recommendation.decision_factors[0]}</span>
            </div>
            <span className="text-[10px] text-slate-400">{run.recommendation.disclaimer}</span>
          </div>
        ) : null}
      </div>
    );
  }

  if (activeTab === "security") {
    return (
      <div className="diff-panel subpanel-scroll" data-testid="security-findings-panel">
        <div className="diff-file">
          <ShieldCheck size={13} />
          <span>Deterministic Security Policy Engine</span>
          <span className="diff-file-tag">{run.security_status}</span>
        </div>
        {run.security_findings.length === 0 ? (
          <div className="p-3 text-xs text-slate-400">
            {run.status === "CLARIFICATION_REQUIRED"
              ? "Security analysis runs once specification inputs are provided."
              : "No policy violations detected."}
          </div>
        ) : (
          run.security_findings.map((finding) => (
            <div key={finding.rule_id} className="sec-row" data-testid={`security-finding-${finding.rule_id}`}>
              <div className="sec-row-head">
                <StatusPill
                  status={finding.repaired ? "repaired" : finding.severity}
                  label={finding.repaired ? "REPAIRED" : finding.severity}
                  testId={`security-finding-${finding.rule_id}-badge`}
                />
                <strong className="text-slate-200 font-mono text-[10px]">{finding.rule_id}</strong>
                <span className="text-slate-200">{finding.issue}</span>
              </div>
              <small>Remediation: {finding.remediation}</small>
            </div>
          ))
        )}
      </div>
    );
  }

  if (activeTab === "terraform") {
    if (!run.terraform.unlocked) {
      return (
        <div className="diff-panel p-4 flex items-center gap-3 text-slate-300 text-xs" data-testid="terraform-locked-panel">
          <LockKeyhole size={16} className="text-amber-400 shrink-0" />
          <div>
            <strong className="block text-slate-200">Terraform Generation Locked</strong>
            <span className="text-slate-400 text-[11px]">
              Approve the architecture recommendation in the right panel to unlock review-only HCL generation and validation.
            </span>
          </div>
        </div>
      );
    }
    const activeFile = run.terraform.files.find((f) => f.filename === selectedTfFile) ?? run.terraform.files[0];
    return (
      <div className="diff-panel" data-testid="terraform-files-panel">
        <div className="tf-tabs">
          {run.terraform.files.map((file) => (
            <button
              key={file.filename}
              type="button"
              onClick={() => setSelectedTfFile(file.filename)}
              className={`tf-tab ${activeFile?.filename === file.filename ? "is-active" : ""}`}
              data-testid={`tf-file-tab-${file.filename}`}
            >
              {file.filename}
            </button>
          ))}
          {run.validation ? (
            <span className="ml-auto">
              <StatusPill
                status={run.validation.status}
                label={`${run.validation.status}${run.validation.simulated ? " · SIM" : ""}`}
                testId="tf-validation-badge"
              />
            </span>
          ) : null}
        </div>
        {activeFile ? (
          <pre className="tf-code" data-testid="tf-file-content">
            {activeFile.content}
          </pre>
        ) : null}
      </div>
    );
  }

  // Default tab: Validation & Diff (or Clarifying Questions when paused)
  if (run.status === "CLARIFICATION_REQUIRED") {
    return (
      <div className="clarification-panel subpanel-scroll" data-testid="clarification-panel">
        <div className="clarification-banner" data-testid="clarification-banner">
          <HelpCircle size={15} />
          <span>Execution paused · {run.missing_questions.length} answer(s) required</span>
        </div>
        <form
          className="clarify-form"
          onSubmit={(e) => {
            e.preventDefault();
            onClarify(clarifyInputs);
          }}
        >
          {run.missing_questions.map((q, index) => (
            <div className="clarify-field" key={q.field} data-testid={`clarification-question-${index + 1}`}>
              <label htmlFor={`clarify-${q.field}`}>
                <span className="question-number mr-1.5">0{index + 1}</span>
                {q.question}
              </label>
              <input
                id={`clarify-${q.field}`}
                data-testid={`clarify-input-${q.field}`}
                type={q.field === "expected_users_per_day" || q.field === "budget_monthly_usd" ? "number" : "text"}
                placeholder={
                  q.field === "application"
                    ? "e.g. FastAPI, Node.js, Django"
                    : q.field === "expected_users_per_day"
                      ? "e.g. 5000"
                      : "e.g. 100"
                }
                value={clarifyInputs[q.field] ?? ""}
                onChange={(e) => setClarifyInputs((prev) => ({ ...prev, [q.field]: e.target.value }))}
              />
            </div>
          ))}
          <div className="flex items-center justify-between pt-1">
            <span className="text-[10px] text-slate-400">Or reply directly in the chat prompt box.</span>
            <Button size="sm" type="submit" disabled={isBusy} data-testid="submit-clarification-btn">
              Submit Answers & Resume
            </Button>
          </div>
        </form>
      </div>
    );
  }

  return (
    <div className="diff-panel subpanel-scroll" data-testid="policy-diff-panel">
      <div className="diff-file" data-testid="diff-file">
        <GitCompareArrows size={13} />
        <span>
          {run.repair_diff_lines.length > 0
            ? "security_group.tf · Bounded Auto-Repair Diff"
            : "Normalized InfraSpec & Validation Status"}
        </span>
        <span className="diff-file-tag">
          {run.validation ? `${run.validation.status}${run.validation.simulated ? " · SIMULATED" : ""}` : run.intent_source}
        </span>
      </div>

      {run.repair_diff_lines.length > 0 ? (
        <div className="diff-code" data-testid="diff-code">
          {run.repair_diff_lines.map((line, idx) => {
            const cls = line.startsWith("-") ? "diff-remove" : line.startsWith("+") ? "diff-add" : "diff-context";
            return (
              <div className={`diff-line ${cls}`} key={`${idx}-${line}`}>
                <span>{idx + 18}</span>
                <code>{line}</code>
              </div>
            );
          })}
        </div>
      ) : (
        <div className="p-2.5 grid grid-cols-2 gap-1.5 text-[10px] font-mono text-slate-300 border-b border-slate-800">
          <div>app: {run.spec.application ?? "—"}</div>
          <div>database: {run.spec.database ?? "None"}</div>
          <div>users/day: {run.spec.expected_users_per_day ?? "—"}</div>
          <div>budget: {run.spec.budget_monthly_usd != null ? `$${run.spec.budget_monthly_usd}/mo` : "Uncapped"}</div>
          <div>security: {run.spec.security_level ?? "standard"}</div>
          <div>availability: {run.spec.availability ?? "standard"}</div>
        </div>
      )}

      {run.repair_attempts.length > 0 ? (
        <div className="attempts" data-testid="repair-attempts">
          {run.repair_attempts.map((attempt) => {
            const rejected = attempt.result === "REJECTED_INSECURE_FIX";
            return (
              <div
                className={`attempt-row ${rejected ? "attempt-fail" : "attempt-pass"}`}
                key={attempt.number}
                data-testid={`repair-attempt-${attempt.number}`}
              >
                <span className="attempt-icon">
                  {rejected ? <XCircle size={13} /> : <CheckCircle2 size={13} />}
                </span>
                <span>
                  <strong>
                    Attempt {attempt.number} · {attempt.result}
                  </strong>
                  <small>{attempt.error}</small>
                </span>
                <span className="attempt-time">{attempt.timestamp}</span>
              </div>
            );
          })}
        </div>
      ) : null}

      {run.validation ? (
        <div className="px-2.5 py-2 border-t border-slate-800 text-[10px] text-slate-300" data-testid="validation-result-banner">
          <strong>Validation:</strong> {run.validation.message}
        </div>
      ) : null}
    </div>
  );
}

function ApprovalCard({
  run,
  onApproveArchitecture,
  onApproveDeployment,
  onAbort,
  onReset,
  isBusy,
}: {
  run: RunResponse | null;
  onApproveArchitecture: () => void;
  onApproveDeployment: () => void;
  onAbort: () => void;
  onReset: () => void;
  isBusy: boolean;
}) {
  if (!run) {
    return (
      <section className="approval-card" data-testid="approval-card">
        <div className="approval-card-top">
          <div>
            <span className="eyebrow">Human-In-The-Loop Approval Gate</span>
            <h2>Awaiting infrastructure prompt</h2>
          </div>
          <StatusPill status="muted" label="Idle" testId="approval-state-pill" />
        </div>
        <p className="approval-description">
          Submit a requirement or run a demo scenario to extract an InfraSpec, compare AWS/Azure/GCP, and evaluate deterministic cost & security checks.
        </p>
      </section>
    );
  }

  const isClarifying = run.status === "CLARIFICATION_REQUIRED";
  const awaitingArch = run.status === "AWAITING_ARCHITECTURE_APPROVAL";
  const awaitingDeploy = run.status === "AWAITING_DEPLOYMENT_APPROVAL";
  const deployed = run.status === "DEPLOYED_PLAN_ONLY";
  const aborted = run.status === "ABORTED";

  const budgetVal = run.spec.budget_monthly_usd;
  const estCost = run.recommendation?.monthly_cost_usd;
  const budgetSummary =
    estCost == null
      ? "Pending"
      : budgetVal == null
        ? `$${estCost.toFixed(2)}/mo (No cap)`
        : estCost <= budgetVal
          ? `Within $${budgetVal}/mo`
          : `Over $${budgetVal}/mo ($${estCost.toFixed(2)})`;

  return (
    <section
      className={`approval-card ${deployed ? "approval-approved" : ""} ${aborted ? "approval-aborted" : ""}`}
      data-testid="approval-card"
    >
      <div className="approval-card-top">
        <div>
          <span className="eyebrow" data-testid="approval-eyebrow">
            Active Gate · Human-In-The-Loop Approval
          </span>
          <h2 data-testid="approval-title">
            {deployed
              ? `PLAN-ONLY VERIFIED: ${run.recommendation?.provider ?? "Infra"}`
              : aborted
                ? "ABORTED: Plan quarantined"
                : awaitingDeploy
                  ? `TERRAFORM READY: Approve ${run.recommendation?.provider ?? ""} Deploy`
                  : isClarifying
                    ? "PAUSED: Clarifying inputs required"
                    : `PROPOSED: ${run.recommendation?.provider ?? ""} · ${run.recommendation?.services.join(", ") ?? ""}`}
          </h2>
        </div>
        <StatusPill
          status={run.status}
          label={
            deployed
              ? "Plan-Only"
              : aborted
                ? "Aborted"
                : awaitingDeploy
                  ? "Deploy Gate"
                  : isClarifying
                    ? "Clarify"
                    : "Arch Gate"
          }
          testId="approval-state-pill"
        />
      </div>

      <p className="approval-description" data-testid="approval-description">
        {deployed
          ? run.deployment?.message ?? "Deployment completed in simulated plan-only mode."
          : aborted
            ? "Execution was stopped before deployment. Reset the plan or submit a modified prompt."
            : awaitingDeploy
              ? "Architecture approved and Terraform artifacts generated. Explicit deployment approval is required next."
              : isClarifying
                ? "Provide the missing specification inputs so provider comparison and security scoring can run."
                : "Architecture approval unlocks Terraform generation and validation. Nothing deploys without explicit approval."}
      </p>

      <div className="approval-metrics" data-testid="approval-metrics">
        <span>
          <strong>Budget</strong>
          <em className={budgetVal != null && estCost != null && estCost > budgetVal ? "metric-warn" : "metric-good"}>
            {budgetSummary}
          </em>
        </span>
        <span>
          <strong>Security</strong>
          <em className={run.security_status.includes("Critical") || run.security_status.includes("Remediation") ? "metric-warn" : "metric-good"}>
            {run.security_status}
          </em>
        </span>
      </div>

      <div className="approval-actions" data-testid="approval-actions">
        {awaitingArch ? (
          <Button
            className="approve-button"
            data-testid="approve-changes-btn"
            onClick={onApproveArchitecture}
            disabled={isBusy}
          >
            <CheckCircle2 size={14} />
            Approve Architecture & Generate Terraform
          </Button>
        ) : awaitingDeploy ? (
          <Button
            className="approve-button"
            data-testid="approve-deploy-btn"
            onClick={onApproveDeployment}
            disabled={isBusy}
          >
            <CheckCircle2 size={14} />
            Approve Deployment (Plan-Only)
          </Button>
        ) : deployed || aborted ? (
          <Button
            variant="outline"
            className="flex-1 h-[27px] text-[10px]"
            data-testid="reset-plan-btn"
            onClick={onReset}
            disabled={isBusy}
          >
            <RotateCcw size={13} />
            Reset Plan to Review Gate
          </Button>
        ) : (
          <Button className="approve-button" data-testid="approve-changes-btn" disabled>
            <CheckCircle2 size={14} />
            Answer Clarifying Questions First
          </Button>
        )}

        {awaitingArch || awaitingDeploy || isClarifying ? (
          <Button
            variant="outline"
            className="abort-button"
            data-testid="abort-changes-btn"
            onClick={onAbort}
            disabled={isBusy}
          >
            <XCircle size={14} />
            Abort Plan
          </Button>
        ) : null}
      </div>

      <div className="approval-footnote" data-testid="approval-footnote">
        {deployed && run.monitoring
          ? `SIMULATED: ${run.monitoring.healthy_resources} resources checked · Opt: ${run.monitoring.recommendation}`
          : run.terraform.unlocked
            ? `Terraform: ${run.terraform.files.length} files generated · Validation: ${run.validation?.status ?? "N/A"}`
            : `Run ID: ${run.run_id.slice(0, 8)} · Approval gates: Arch=${run.approvals.architecture_approved ? "✓" : "○"} Deploy=${run.approvals.deployment_approved ? "✓" : "○"}`}
      </div>
    </section>
  );
}

export default function Home() {
  const queryClient = useQueryClient();
  const [navSection, setNavSection] = useState<NavSection>("dashboard");
  const [topologyView, setTopologyView] = useState<CenterUpperTab>("topology");
  const [lowerTab, setLowerTab] = useState<CenterLowerTab>("validation");
  const [auditTab, setAuditTab] = useState<AuditSubTab>("timeline");
  const [zoom, setZoom] = useState<number>(1);
  const [activeRun, setActiveRun] = useState<RunResponse | null>(null);
  const [selectedScenarioId, setSelectedScenarioId] = useState<string>("aws-repair");
  const [environment, setEnvironment] = useState<string>("stg-env-west");
  const [promptText, setPromptText] = useState<string>("");
  const [promptMode, setPromptMode] = useState<"new" | "modify">("new");
  const [helpOpen, setHelpOpen] = useState<boolean>(false);

  const healthQuery = useQuery({ queryKey: ["health"], queryFn: fetchHealth, retry: false });
  const scenariosQuery = useQuery({ queryKey: ["scenarios"], queryFn: fetchScenarios, retry: false });
  const runsQuery = useQuery({ queryKey: ["runs"], queryFn: fetchRuns, retry: false });
  const prefsQuery = useQuery({ queryKey: ["preferences"], queryFn: fetchPreferences, retry: false });

  const [prefsDraft, setPrefsDraft] = useState<PreferencesModel>({
    preferred_provider: null,
    default_environment: "stg-env-west",
    default_budget_usd: 100,
  });

  useEffect(() => {
    if (prefsQuery.data) {
      setPrefsDraft(prefsQuery.data);
      setEnvironment(prefsQuery.data.default_environment || "stg-env-west");
    }
  }, [prefsQuery.data]);

  const didInitRun = useRef(false);

  // Restore the latest run from SQLite history on initial load if none is active.
  useEffect(() => {
    if (!didInitRun.current && !activeRun && runsQuery.data && runsQuery.data.length > 0) {
      didInitRun.current = true;
      fetchRun(runsQuery.data[0].run_id)
        .then((run) => setActiveRun(run))
        .catch(() => {});
    }
  }, [activeRun, runsQuery.data]);

  const scenarios: ScenarioInfo[] = scenariosQuery.data ?? [];

  const syncRun = (run: RunResponse) => {
    setActiveRun(run);
    if (run.status === "CLARIFICATION_REQUIRED") {
      setLowerTab("validation");
      setPromptMode("modify");
    } else {
      setPromptMode("new");
    }
    queryClient.invalidateQueries({ queryKey: ["runs"] });
  };

  const createMutation = useMutation({
    mutationFn: createRun,
    onSuccess: (run) => {
      syncRun(run);
      setPromptText("");
      toast.success("Pipeline executed", {
        description:
          run.status === "CLARIFICATION_REQUIRED"
            ? "Paused for clarifying specification inputs."
            : `Recommended ${run.recommendation?.provider ?? "architecture"} ($${run.recommendation?.monthly_cost_usd.toFixed(2) ?? "0"}/mo).`,
      });
    },
    onError: (err) => toast.error("Analysis failed", { description: extractErrorMessage(err) }),
  });

  const modifyMutation = useMutation({
    mutationFn: ({ runId, instruction }: { runId: string; instruction: string }) => modifyRun(runId, instruction),
    onSuccess: (run) => {
      syncRun(run);
      setPromptText("");
      toast.info("Plan modified", { description: "Re-evaluated comparison, cost, and security; approvals reset." });
    },
    onError: (err) => toast.error("Modification failed", { description: extractErrorMessage(err) }),
  });

  const clarifyMutation = useMutation({
    mutationFn: ({
      runId,
      answers,
      reply,
    }: {
      runId: string;
      answers: Record<string, string>;
      reply?: string;
    }) => clarifyRun(runId, { answers, reply }),
    onSuccess: (run) => {
      syncRun(run);
      setPromptText("");
      toast.success(
        run.status === "CLARIFICATION_REQUIRED" ? "Partial clarification saved" : "Specification complete — plan ready"
      );
    },
    onError: (err) => toast.error("Clarification failed", { description: extractErrorMessage(err) }),
  });

  const approveArchMutation = useMutation({
    mutationFn: approveArchitecture,
    onSuccess: (run) => {
      syncRun(run);
      setLowerTab("terraform");
      toast.success("Architecture approved", {
        description: `Unlocked ${run.terraform.files.length} Terraform files (${run.validation?.status ?? "validated"}).`,
      });
    },
    onError: (err) => toast.error("Approval failed", { description: extractErrorMessage(err) }),
  });

  const approveDeployMutation = useMutation({
    mutationFn: approveDeployment,
    onSuccess: (run) => {
      syncRun(run);
      toast.success("Deployment gate completed", {
        description: run.deployment?.message ?? "Plan-only verification complete.",
      });
    },
    onError: (err) => toast.error("Deployment failed", { description: extractErrorMessage(err) }),
  });

  const abortMutation = useMutation({
    mutationFn: (runId: string) => abortRun(runId),
    onSuccess: (run) => {
      syncRun(run);
      toast.error("Pipeline aborted", { description: "Proposed infrastructure has been quarantined." });
    },
    onError: (err) => toast.error("Abort failed", { description: extractErrorMessage(err) }),
  });

  const resetMutation = useMutation({
    mutationFn: resetRun,
    onSuccess: (run) => {
      syncRun(run);
      toast.info("Plan reset", { description: "Returned to fresh review state." });
    },
    onError: (err) => toast.error("Reset failed", { description: extractErrorMessage(err) }),
  });

  const savePrefsMutation = useMutation({
    mutationFn: updatePreferences,
    onSuccess: (saved) => {
      queryClient.setQueryData(["preferences"], saved);
      setEnvironment(saved.default_environment);
      toast.success("Preferences saved to SQLite HistoryStore");
    },
    onError: (err) => toast.error("Failed to save preferences", { description: extractErrorMessage(err) }),
  });

  const isBusy =
    createMutation.isPending ||
    modifyMutation.isPending ||
    clarifyMutation.isPending ||
    approveArchMutation.isPending ||
    approveDeployMutation.isPending ||
    abortMutation.isPending ||
    resetMutation.isPending;

  const runDemoScenario = (scenarioId: string) => {
    const scenario = scenarios.find((s) => s.id === scenarioId);
    if (!scenario) return;
    setSelectedScenarioId(scenarioId);
    setNavSection("dashboard");
    setPromptMode("new");
    createMutation.mutate({
      request: scenario.prompt,
      scenario_id: scenario.id,
      environment,
    });
  };

  const handleSubmitPrompt = () => {
    const trimmed = promptText.trim();
    if (!trimmed) {
      toast.error("Enter an infrastructure request first.");
      return;
    }
    if (activeRun && activeRun.status === "CLARIFICATION_REQUIRED" && promptMode === "modify") {
      clarifyMutation.mutate({ runId: activeRun.run_id, answers: {}, reply: trimmed });
      return;
    }
    if (activeRun && promptMode === "modify") {
      modifyMutation.mutate({ runId: activeRun.run_id, instruction: trimmed });
      return;
    }
    createMutation.mutate({
      request: trimmed,
      environment,
    });
  };

  const rerunCurrent = () => {
    if (activeRun) {
      createMutation.mutate({
        request: activeRun.request.split(" | Modification:")[0],
        scenario_id: activeRun.scenario_id,
        environment,
      });
      return;
    }
    runDemoScenario(selectedScenarioId);
  };

  const openRunFromHistory = async (runId: string) => {
    try {
      const loaded = await fetchRun(runId);
      setActiveRun(loaded);
      setNavSection("dashboard");
      toast.info(`Loaded run ${runId.slice(0, 8)}`);
    } catch (err) {
      toast.error("Could not load run", { description: extractErrorMessage(err) });
    }
  };

  const budgetDisplay = useMemo(() => {
    if (activeRun?.spec.budget_monthly_usd != null) return `$${activeRun.spec.budget_monthly_usd}/mo`;
    if (prefsDraft.default_budget_usd != null) return `$${prefsDraft.default_budget_usd}/mo`;
    return "Uncapped";
  }, [activeRun?.spec.budget_monthly_usd, prefsDraft.default_budget_usd]);

  const apiConnected = healthQuery.isSuccess;
  const deploymentMode = healthQuery.data?.deployment_mode ?? (apiConnected ? "connected" : "offline");

  return (
    <div className="cloudops-app" data-testid="cloudops-app">
      <aside className="nav-rail" data-testid="nav-rail">
        <div className="rail-brand" data-testid="rail-brand">
          <Cloud size={17} />
        </div>
        <nav className="rail-nav" aria-label="Primary navigation" data-testid="primary-navigation">
          {[
            { icon: Menu, label: "Dashboard", id: "dashboard" as const },
            { icon: Layers3, label: `History (${runsQuery.data?.length ?? 0})`, id: "history" as const },
            { icon: Network, label: "Topology & Compare", id: "topology" as const },
            { icon: ScrollText, label: "Audit & IaC", id: "audit" as const },
            { icon: Settings, label: "Settings", id: "settings" as const },
          ].map(({ icon: Icon, label, id }) => (
            <button
              type="button"
              className={`rail-button ${navSection === id ? "is-active" : ""}`}
              key={id}
              aria-label={label}
              data-testid={`nav-${id}`}
              onClick={() => setNavSection(id)}
            >
              <Icon size={16} />
              <span>{label}</span>
            </button>
          ))}
        </nav>
      </aside>

      <main className="workspace" data-testid="workspace">
        <header className="top-bar" data-testid="top-bar">
          <div className="brand-lockup" data-testid="brand-lockup">
            <div className="brand-symbol">
              <Zap size={16} fill="currentColor" />
            </div>
            <div>
              <strong data-testid="brand-title">CloudOps-Agent Platform</strong>
              <span data-testid="brand-subtitle">Intent → Spec → Multi-Cloud → Approval → IaC</span>
            </div>
          </div>

          <div className="top-bar-spacer" />

          <div className="environment-control" data-testid="environment-control">
            <span className="top-label">Environment</span>
            <select
              className="env-select"
              aria-label="Target environment"
              data-testid="environment-select"
              value={environment}
              onChange={(e) => setEnvironment(e.target.value)}
            >
              {ENVIRONMENTS.map((env) => (
                <option key={env} value={env}>
                  {env}
                </option>
              ))}
            </select>
            <ChevronDown size={12} />
          </div>

          <div className={`live-status ${apiConnected ? "" : "is-offline"}`} data-testid="live-status">
            <span className="live-dot" />
            {apiConnected ? `API · ${deploymentMode}` : "API Offline"}
          </div>

          <div className="budget-cap" data-testid="budget-cap">
            <span>Budget Cap</span>
            <strong>{budgetDisplay}</strong>
          </div>

          <button
            type="button"
            className="top-icon-button"
            aria-label="Workflow & safety guide"
            data-testid="top-help-button"
            onClick={() => setHelpOpen(true)}
          >
            <HelpCircle size={15} />
          </button>
        </header>

        <PipelineStepper steps={activeRun?.pipeline_steps ?? DEFAULT_PIPELINE_STEPS} />

        {navSection === "history" ? (
          <div className="subview-container" data-testid="history-view">
            <div className="subview-card">
              <div className="flex items-center justify-between mb-3">
                <div>
                  <h2 className="text-sm font-semibold text-slate-100">SQLite Run History & Audit Records</h2>
                  <p className="text-xs text-slate-400">Persisted runs from CloudOps HistoryStore. Select any run to inspect or continue.</p>
                </div>
                <Button size="sm" variant="outline" onClick={() => setNavSection("dashboard")}>
                  Back to Dashboard
                </Button>
              </div>
              {!runsQuery.data?.length ? (
                <p className="text-xs text-slate-400">No workflow runs recorded yet.</p>
              ) : (
                <table className="history-table">
                  <thead>
                    <tr>
                      <th>Run ID</th>
                      <th>Status</th>
                      <th>Provider</th>
                      <th>Est. Cost</th>
                      <th>Request</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {runsQuery.data.map((item) => (
                      <tr key={item.run_id} data-testid={`history-row-${item.run_id}`}>
                        <td className="font-mono text-slate-300">{item.run_id.slice(0, 8)}</td>
                        <td>
                          <StatusPill status={item.status} testId={`history-status-${item.run_id}`} />
                        </td>
                        <td>{item.selected_provider ?? "—"}</td>
                        <td className="font-mono">{item.estimated_cost_usd != null ? `$${item.estimated_cost_usd.toFixed(2)}` : "—"}</td>
                        <td className="max-w-md truncate text-slate-300">{item.request}</td>
                        <td>
                          <Button size="xs" variant="outline" onClick={() => openRunFromHistory(item.run_id)}>
                            Open
                          </Button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        ) : navSection === "settings" ? (
          <div className="subview-container" data-testid="settings-view">
            <div className="subview-card">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-sm font-semibold text-slate-100">Preferences & Runtime Safety Boundaries</h2>
                  <p className="text-xs text-slate-400">Stored in SQLite HistoryStore and applied to provider scoring and defaults.</p>
                </div>
                <Button size="sm" variant="outline" onClick={() => setNavSection("dashboard")}>
                  Back to Dashboard
                </Button>
              </div>
              <div className="settings-grid">
                <div className="settings-field">
                  <label htmlFor="pref-provider">Preferred Provider Bonus</label>
                  <select
                    id="pref-provider"
                    value={prefsDraft.preferred_provider ?? ""}
                    onChange={(e) =>
                      setPrefsDraft((p) => ({ ...p, preferred_provider: e.target.value || null }))
                    }
                  >
                    <option value="">None (pure deterministic score)</option>
                    <option value="AWS">AWS (+5% preference weight)</option>
                    <option value="Azure">Azure (+5% preference weight)</option>
                    <option value="GCP">GCP (+5% preference weight)</option>
                  </select>
                </div>
                <div className="settings-field">
                  <label htmlFor="pref-env">Default Environment</label>
                  <select
                    id="pref-env"
                    value={prefsDraft.default_environment}
                    onChange={(e) => setPrefsDraft((p) => ({ ...p, default_environment: e.target.value }))}
                  >
                    {ENVIRONMENTS.map((env) => (
                      <option key={env} value={env}>
                        {env}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="settings-field">
                  <label htmlFor="pref-budget">Default Monthly Budget Cap (USD)</label>
                  <input
                    id="pref-budget"
                    type="number"
                    min={0}
                    value={prefsDraft.default_budget_usd ?? ""}
                    onChange={(e) =>
                      setPrefsDraft((p) => ({
                        ...p,
                        default_budget_usd: e.target.value === "" ? null : Number(e.target.value),
                      }))
                    }
                  />
                </div>
              </div>
              <div className="mt-4 flex items-center gap-3">
                <Button
                  size="sm"
                  disabled={savePrefsMutation.isPending}
                  onClick={() => savePrefsMutation.mutate(prefsDraft)}
                  data-testid="save-preferences-btn"
                >
                  Save Preferences
                </Button>
                {healthQuery.data ? (
                  <span className="text-[11px] font-mono text-slate-400">
                    allow_real_deploy={String(healthQuery.data.allow_real_deploy)} · terraform_cli=
                    {String(healthQuery.data.terraform_available)} · gemini=
                    {String(healthQuery.data.gemini_configured)}
                  </span>
                ) : null}
              </div>
            </div>
          </div>
        ) : navSection === "topology" ? (
          <div className="subview-container" data-testid="topology-focus-view">
            <div className="subview-card">
              <div className="flex items-center justify-between mb-2">
                <h2 className="text-sm font-semibold text-slate-100">Architectural Topology & Multi-Cloud Comparison</h2>
                <Button size="sm" variant="outline" onClick={() => setNavSection("dashboard")}>
                  Back to Dashboard
                </Button>
              </div>
              <TopologyMap run={activeRun} zoom={zoom} />
              <div className="mt-3">
                <LowerAnalysisPanel
                  run={activeRun}
                  activeTab="comparison"
                  onClarify={(answers) =>
                    activeRun && clarifyMutation.mutate({ runId: activeRun.run_id, answers })
                  }
                  isBusy={isBusy}
                />
              </div>
            </div>
          </div>
        ) : navSection === "audit" ? (
          <div className="subview-container" data-testid="audit-focus-view">
            <div className="subview-card">
              <div className="flex items-center justify-between mb-3">
                <h2 className="text-sm font-semibold text-slate-100">Security Findings, Terraform Artifacts & Logs</h2>
                <Button size="sm" variant="outline" onClick={() => setNavSection("dashboard")}>
                  Back to Dashboard
                </Button>
              </div>
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
                <LowerAnalysisPanel
                  run={activeRun}
                  activeTab="security"
                  onClarify={(answers) =>
                    activeRun && clarifyMutation.mutate({ runId: activeRun.run_id, answers })
                  }
                  isBusy={isBusy}
                />
                <LowerAnalysisPanel
                  run={activeRun}
                  activeTab="terraform"
                  onClarify={(answers) =>
                    activeRun && clarifyMutation.mutate({ runId: activeRun.run_id, answers })
                  }
                  isBusy={isBusy}
                />
              </div>
            </div>
          </div>
        ) : (
          <div className="dashboard-grid" data-testid="dashboard-grid">
            <section className="panel left-panel" data-testid="ai-collaboration-panel">
              <PanelTitle
                icon={Bot}
                meta={activeRun ? activeRun.intent_source : "ready"}
                testId="ai-panel-heading"
              >
                AI Collaboration & Chat
              </PanelTitle>
              <div className="scenario-bar" data-testid="scenario-bar">
                <span className="scenario-icon">
                  <Bot size={13} />
                </span>
                <span data-testid="scenario-bar-label">
                  {activeRun ? `Run ${activeRun.run_id.slice(0, 8)} · ${activeRun.status}` : "CloudOps Workflow Agent"}
                </span>
              </div>

              <div className="chat-stream" data-testid="chat-stream">
                {!activeRun ? (
                  <div className="chat-message chat-message-bot" data-testid="chat-empty-message">
                    <div className="avatar avatar-bot">
                      <Bot size={13} />
                    </div>
                    <div className="chat-message-body">
                      <div className="chat-message-meta">
                        <strong>CloudOps Agent</strong>
                        <span>ready</span>
                      </div>
                      <p>
                        Describe your application, expected daily traffic, database, security requirements, and budget below—or pick a demo scenario from the bottom bar to run the live backend workflow.
                      </p>
                    </div>
                  </div>
                ) : (
                  activeRun.chat_messages.map((msg, idx) => (
                    <div
                      className={`chat-message ${msg.role === "agent" ? "chat-message-bot" : ""}`}
                      key={msg.id}
                      data-testid={`chat-message-${idx + 1}`}
                    >
                      <div className={`avatar ${msg.role === "agent" ? "avatar-bot" : "avatar-human"}`}>
                        {msg.role === "agent" ? <Bot size={13} /> : "U"}
                      </div>
                      <div className="chat-message-body">
                        <div className="chat-message-meta">
                          <strong>{msg.author}</strong>
                          <span>{msg.timestamp} UTC</span>
                        </div>
                        <p>{msg.message}</p>
                      </div>
                    </div>
                  ))
                )}
              </div>

              <div className="impact-card" data-testid="impact-card">
                <div className="impact-header">
                  <span>Proposed impact</span>
                  <span className="sim-tag" data-testid="impact-source-tag">
                    {activeRun?.impact.source ?? "ESTIMATED SNAPSHOT"}
                  </span>
                </div>
                <div className="impact-metrics">
                  <div data-testid="impact-resources">
                    <strong>{activeRun ? activeRun.impact.resources_count || "—" : "—"}</strong>
                    <span>Resources</span>
                  </div>
                  <div data-testid="impact-cost">
                    <strong>
                      {activeRun?.impact.estimated_monthly_usd != null
                        ? `$${activeRun.impact.estimated_monthly_usd.toFixed(2)}`
                        : "—"}
                    </strong>
                    <span>Est. monthly</span>
                  </div>
                  <div data-testid="impact-risk">
                    <strong
                      className={
                        activeRun?.impact.risk_level === "Low"
                          ? "text-success"
                          : activeRun?.impact.risk_level === "High"
                            ? "text-red-400"
                            : "text-warn"
                      }
                    >
                      {activeRun?.impact.risk_level ?? "—"}
                    </strong>
                    <span>Risk level</span>
                  </div>
                </div>
              </div>

              <div className="prompt-box-wrap" data-testid="prompt-input">
                <div className="prompt-mode-row">
                  <div className="prompt-mode-tabs">
                    <button
                      type="button"
                      className={`prompt-mode-pill ${promptMode === "new" ? "is-active" : ""}`}
                      onClick={() => setPromptMode("new")}
                      data-testid="prompt-mode-new"
                    >
                      New Request
                    </button>
                    {activeRun ? (
                      <button
                        type="button"
                        className={`prompt-mode-pill ${promptMode === "modify" ? "is-active" : ""}`}
                        onClick={() => setPromptMode("modify")}
                        data-testid="prompt-mode-modify"
                      >
                        {activeRun.status === "CLARIFICATION_REQUIRED" ? "Answer Clarify" : "Modify Plan"}
                      </button>
                    ) : null}
                  </div>
                  <span className="text-[9px] font-mono text-slate-500">⌘ + ↵</span>
                </div>
                <div className="prompt-input-row">
                  <textarea
                    className="prompt-textarea"
                    data-testid="prompt-textarea"
                    placeholder={
                      promptMode === "modify" && activeRun
                        ? activeRun.status === "CLARIFICATION_REQUIRED"
                          ? "e.g. FastAPI with PostgreSQL for 5000 users/day under $100/month"
                          : "e.g. Increase budget to $150/month or prefer GCP"
                        : "e.g. Deploy Dockerized FastAPI with PostgreSQL for 5000 users/day under $100/month with strict HTTPS"
                    }
                    value={promptText}
                    onChange={(e) => setPromptText(e.target.value)}
                    onKeyDown={(e) => {
                      if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
                        e.preventDefault();
                        handleSubmitPrompt();
                      }
                    }}
                  />
                  <Button
                    type="button"
                    variant="default"
                    size="icon-xs"
                    aria-label="Send prompt"
                    data-testid="send-prompt-button"
                    disabled={isBusy}
                    onClick={handleSubmitPrompt}
                  >
                    <ArrowRight size={13} />
                  </Button>
                </div>
              </div>
            </section>

            <section className="panel center-panel" data-testid="architecture-panel">
              <PanelTitle
                icon={Network}
                meta={activeRun?.recommendation ? activeRun.recommendation.provider : "unassigned"}
                testId="architecture-panel-heading"
              >
                Architectural State
              </PanelTitle>
              <div className="view-tabs" data-testid="architecture-view-tabs">
                <button
                  type="button"
                  className={`view-tab ${topologyView === "topology" ? "is-active" : ""}`}
                  onClick={() => setTopologyView("topology")}
                  data-testid="topology-map-tab"
                >
                  Topology Map
                </button>
                <button
                  type="button"
                  className={`view-tab ${topologyView === "visual" ? "is-active" : ""}`}
                  onClick={() => setTopologyView("visual")}
                  data-testid="visual-diagram-tab"
                >
                  Visual Diagram
                </button>
                <span className="view-tools">
                  <button
                    type="button"
                    aria-label="Zoom out"
                    data-testid="zoom-out-button"
                    onClick={() => setZoom((z) => Math.max(0.75, Number((z - 0.1).toFixed(2))))}
                  >
                    <Search size={11} />-
                  </button>
                  <button
                    type="button"
                    aria-label="Zoom in"
                    data-testid="zoom-in-button"
                    onClick={() => setZoom((z) => Math.min(1.25, Number((z + 0.1).toFixed(2))))}
                  >
                    <Search size={11} />+
                  </button>
                  <button
                    type="button"
                    aria-label="Fit diagram"
                    data-testid="fit-diagram-button"
                    onClick={() => setZoom(1)}
                  >
                    <Maximize2 size={13} />
                  </button>
                </span>
              </div>

              {topologyView === "topology" ? (
                <TopologyMap run={activeRun} zoom={zoom} />
              ) : (
                <div className="visual-diagram" data-testid="visual-diagram">
                  <div className="visual-orbit orbit-one" />
                  <div className="visual-orbit orbit-two" />
                  <div className="visual-core">
                    <GitCompareArrows size={22} />
                    <span>{activeRun?.recommendation?.provider ?? "Awaiting Spec"}</span>
                    <strong>{activeRun?.status ?? "IDLE"}</strong>
                  </div>
                  <span className="visual-label visual-label-a">
                    {activeRun?.recommendation?.services[1] ?? "Ingress"}
                  </span>
                  <span className="visual-label visual-label-b">
                    {activeRun?.recommendation?.services[0] ?? "Compute"}
                  </span>
                  <span className="visual-label visual-label-c">
                    {activeRun?.recommendation?.services[2] ?? activeRun?.spec.database ?? "Storage"}
                  </span>
                </div>
              )}

              <div className="center-divider" />

              <div className="validation-heading" data-testid="validation-heading">
                <div className="flex items-center gap-1">
                  {(
                    [
                      ["validation", "Validation & Diff"],
                      ["comparison", "Providers & Cost"],
                      ["security", `Security (${activeRun?.security_findings.length ?? 0})`],
                      ["terraform", activeRun?.terraform.unlocked ? "Terraform ✓" : "Terraform 🔒"],
                    ] as const
                  ).map(([id, label]) => (
                    <button
                      key={id}
                      type="button"
                      className={`view-tab ${lowerTab === id ? "is-active" : ""}`}
                      onClick={() => setLowerTab(id)}
                      data-testid={`lower-tab-${id}`}
                    >
                      {label}
                    </button>
                  ))}
                </div>
                <span className="sim-tag" data-testid="validation-sim-tag">
                  {activeRun?.simulated === false ? "LIVE" : "SIMULATED / ESTIMATED"}
                </span>
              </div>

              <LowerAnalysisPanel
                run={activeRun}
                activeTab={lowerTab}
                onClarify={(answers) =>
                  activeRun && clarifyMutation.mutate({ runId: activeRun.run_id, answers })
                }
                isBusy={isBusy}
              />
            </section>

            <section className="panel right-panel" data-testid="deployment-panel">
              <PanelTitle icon={Terminal} meta={activeRun?.environment ?? environment} testId="deployment-panel-heading">
                Deployment Terminal & Timeline
              </PanelTitle>

              <ApprovalCard
                run={activeRun}
                onApproveArchitecture={() => activeRun && approveArchMutation.mutate(activeRun.run_id)}
                onApproveDeployment={() => activeRun && approveDeployMutation.mutate(activeRun.run_id)}
                onAbort={() => activeRun && abortMutation.mutate(activeRun.run_id)}
                onReset={() => activeRun && resetMutation.mutate(activeRun.run_id)}
                isBusy={isBusy}
              />

              <div className="right-lower-grid">
                <div className="timeline" data-testid="audit-timeline">
                  <div className="sub-tabs" data-testid="audit-tabs">
                    <button
                      type="button"
                      className={`sub-tab ${auditTab === "timeline" ? "is-selected" : ""}`}
                      onClick={() => setAuditTab("timeline")}
                      data-testid="audit-tab-timeline"
                    >
                      Audit Trail
                    </button>
                    <button
                      type="button"
                      className={`sub-tab ${auditTab === "repair" ? "is-selected" : ""}`}
                      onClick={() => setAuditTab("repair")}
                      data-testid="audit-tab-repair"
                    >
                      Repair ({activeRun?.repair_attempts.length ?? 0})
                    </button>
                    <button
                      type="button"
                      className={`sub-tab ${auditTab === "monitoring" ? "is-selected" : ""}`}
                      onClick={() => setAuditTab("monitoring")}
                      data-testid="audit-tab-monitoring"
                    >
                      Monitor
                    </button>
                  </div>
                  <div className="timeline-list">
                    {!activeRun ? (
                      <p className="text-[10px] text-slate-500">No events yet.</p>
                    ) : auditTab === "repair" ? (
                      activeRun.repair_attempts.length === 0 ? (
                        <p className="text-[10px] text-slate-500">No repair attempts triggered.</p>
                      ) : (
                        activeRun.repair_attempts.map((a) => (
                          <div className="timeline-event" key={a.number}>
                            <span
                              className={`timeline-marker ${a.result === "REJECTED_INSECURE_FIX" ? "timeline-danger" : "timeline-success"}`}
                            />
                            <div>
                              <strong>
                                #{a.number} {a.result}
                              </strong>
                              <span>{a.error}</span>
                            </div>
                          </div>
                        ))
                      )
                    ) : auditTab === "monitoring" ? (
                      activeRun.monitoring ? (
                        <div className="space-y-2 text-[10px] text-slate-300" data-testid="monitoring-summary">
                          <div>
                            <StatusPill status="warning" label="SIMULATED TELEMETRY" testId="monitoring-sim-pill" />
                          </div>
                          <div>CPU Utilization: {activeRun.monitoring.cpu_percent}%</div>
                          <div>Healthy Nodes: {activeRun.monitoring.healthy_resources}</div>
                          <div>Optimization: {activeRun.monitoring.recommendation}</div>
                          <div>Approval Required: {String(activeRun.monitoring.approval_required)}</div>
                        </div>
                      ) : (
                        <p className="text-[10px] text-slate-500">
                          Monitoring activates after deployment gate approval.
                        </p>
                      )
                    ) : (
                      activeRun.timeline.map((ev, index) => (
                        <div className="timeline-event" key={ev.id} data-testid={`timeline-event-${index + 1}`}>
                          <span className={`timeline-marker timeline-${ev.tone}`} />
                          <div>
                            <strong>{ev.label}</strong>
                            <span>{ev.timestamp} UTC</span>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </div>

                <div className="execution-logs" data-testid="execution-logs">
                  <div className="logs-toolbar" data-testid="logs-toolbar">
                    <span>
                      <Terminal size={13} /> Backend Execution Logs
                    </span>
                    <span className="sim-tag" data-testid="logs-sim-tag">
                      {activeRun?.deployment?.simulated === false ? "LIVE" : "SIMULATED / PLAN-ONLY"}
                    </span>
                  </div>
                  <div className="logs-body" data-testid="logs-body">
                    {!activeRun ? (
                      <div className="log-line">Awaiting backend workflow execution...</div>
                    ) : (
                      activeRun.logs.map((entry, index) => (
                        <div
                          className={`log-line ${entry.level === "ERROR" ? "log-danger" : entry.level === "SUCCESS" ? "log-success" : entry.level === "WARN" ? "text-amber-300" : ""}`}
                          key={entry.id}
                          data-testid={`log-line-${index + 1}`}
                        >
                          <span>[{entry.timestamp}] </span>
                          {entry.message}
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </div>
            </section>
          </div>
        )}

        <div className="bottom-controls" data-testid="bottom-controls">
          <div className="scenario-select-wrap" data-testid="scenario-selector-wrap">
            <Play size={13} fill="currentColor" />
            <span className="bottom-label">Run Demo Scenario</span>
            <select
              value={selectedScenarioId}
              onChange={(event) => runDemoScenario(event.target.value)}
              data-testid="run-demo-scenario-select"
              aria-label="Run demo scenario"
              disabled={isBusy || scenarios.length === 0}
            >
              {scenarios.map((option) => (
                <option key={option.id} value={option.id}>
                  {option.title}
                </option>
              ))}
            </select>
            <ChevronDown size={13} />
          </div>
          <button
            type="button"
            className="run-scenario-btn"
            onClick={() => runDemoScenario(selectedScenarioId)}
            disabled={isBusy || scenarios.length === 0}
            data-testid="run-scenario-button"
          >
            <Play size={11} /> Load & Run
          </button>
          <Button
            type="button"
            variant="ghost"
            size="sm"
            className="rerun-button"
            onClick={rerunCurrent}
            disabled={isBusy}
            data-testid="rerun-scenario-button"
          >
            <RotateCcw size={13} /> Re-run
          </Button>
          <span className="bottom-spacer" />
          <span className="bottom-hint" data-testid="keyboard-hint">
            <span>⌘</span> + <span>↵</span> to submit prompt
          </span>
        </div>
      </main>

      {helpOpen ? (
        <div className="modal-backdrop" role="dialog" aria-modal="true" data-testid="help-modal">
          <div className="modal-card">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-sm font-semibold flex items-center gap-2">
                <AlertTriangle size={15} className="text-amber-400" />
                CloudOps-Agent Pipeline & Safety Boundaries
              </h3>
              <Button size="xs" variant="ghost" onClick={() => setHelpOpen(false)}>
                Close
              </Button>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed mb-3">
              Every action runs through the FastAPI orchestrator: Intent Extraction → InfraSpec Normalization → Multi-Cloud Mapping (AWS/Azure/GCP) → Deterministic Cost & Security Analysis → Weighted Recommendation → Explicit Architecture Approval → Terraform Generation & Validation → Explicit Deployment Approval (Plan-Only unless ALLOW_REAL_DEPLOY=true).
            </p>
            <div className="text-[11px] font-mono text-slate-400 space-y-1">
              <div>Backend Mode: {deploymentMode}</div>
              <div>Terraform CLI Installed: {String(healthQuery.data?.terraform_available ?? false)}</div>
              <div>Gemini API Configured: {String(healthQuery.data?.gemini_configured ?? false)}</div>
            </div>
          </div>
        </div>
      ) : null}

      <Toaster richColors />
    </div>
  );
}
