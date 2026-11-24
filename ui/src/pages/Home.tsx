import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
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
  CircleDashed,
  Cloud,
  Database,
  GitCompareArrows,
  Globe2,
  HelpCircle,
  Layers3,
  LockKeyhole,
  Maximize2,
  Menu,
  MoreVertical,
  Network,
  Play,
  RotateCcw,
  ScrollText,
  Search,
  Server,
  Settings,
  ShieldCheck,
  Terminal,
  UserRound,
  Volume2,
  XCircle,
  Zap,
} from "lucide-react";

import { apiGet } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Toaster } from "@/components/ui/sonner";

interface StatusCheck {
  id: string;
  client_name: string;
  timestamp: string;
}

type ScenarioId = "aws-repair" | "clarifying" | "multi-cloud";
type RunState = "awaiting" | "approved" | "aborted";
type NodeState = "healthy" | "warning" | "pending" | "active";

interface Scenario {
  id: ScenarioId;
  title: string;
  shortTitle: string;
  prompt: string;
  description: string;
  pipeline: string;
  accent: "amber" | "blue" | "purple";
}

const scenarios: Record<ScenarioId, Scenario> = {
  "aws-repair": {
    id: "aws-repair",
    title: "AWS Web App with Bug Injection & Auto-Repair",
    shortTitle: "AWS Web App · Auto-Repair",
    prompt: "Set up the AWS web-app under budget, enforce HTTPS and tight ingress.",
    description: "Port 80 was detected in the proposed ingress. The AI patched the listener to TLS 443 after a failed guardrail attempt.",
    pipeline: "Validation Gate",
    accent: "amber",
  },
  clarifying: {
    id: "clarifying",
    title: "Vague Prompt · Clarifying Questions Protocol",
    shortTitle: "Vague Prompt · Clarify",
    prompt: "Deploy our backend API in cloud.",
    description: "The request is paused until sizing, workload shape, and compliance boundaries are confirmed by an engineer.",
    pipeline: "Intent Clarification",
    accent: "blue",
  },
  "multi-cloud": {
    id: "multi-cloud",
    title: "Multi-Cloud Scoring · AWS vs GCP",
    shortTitle: "Multi-Cloud · Scoring",
    prompt: "Choose the best cloud for a regulated customer API.",
    description: "AWS wins on security governance and compliance coverage despite GCP offering a lower estimated monthly cost.",
    pipeline: "Multi-Cloud Evaluation",
    accent: "purple",
  },
};

const scenarioOptions: Array<{ id: ScenarioId; label: string }> = [
  { id: "aws-repair", label: "AWS Web App with Bug Injection & Auto-Repair" },
  { id: "clarifying", label: "Vague Prompt: Clarifying Questions" },
  { id: "multi-cloud", label: "Multi-Cloud Scoring: AWS vs GCP" },
];

const pipelineSteps = [
  { id: "intent", label: "Analyzing Intent", detail: "Pending" },
  { id: "architecture", label: "Proposed Architecture", detail: "Evaluation" },
  { id: "validation", label: "Validation Gate", detail: "Running" },
  { id: "approval", label: "Approval Workflow", detail: "Awaiting input" },
  { id: "execution", label: "Applying Infrastructure", detail: "Pending" },
  { id: "health", label: "Health Verification", detail: "Pending" },
];

const fetchStatusChecks = () => apiGet<StatusCheck[]>("/status");

function statusTone(state: NodeState | RunState) {
  if (state === "healthy" || state === "approved" || state === "active") return "success";
  if (state === "warning" || state === "awaiting") return "warning";
  if (state === "aborted") return "danger";
  return "muted";
}

function StatusPill({ state, children, testId }: { state: NodeState | RunState; children: string; testId: string }) {
  const tone = statusTone(state);
  return (
    <span data-testid={testId} className={`status-pill status-${tone}`}>
      <span className="status-dot" aria-hidden="true" />
      {children}
    </span>
  );
}

function PanelTitle({ icon: Icon, children, meta, testId }: { icon: typeof Activity; children: string; meta?: string; testId: string }) {
  return (
    <div className="panel-heading" data-testid={testId}>
      <div className="panel-heading-title" data-testid={`${testId}-title`}>
        <Icon size={14} strokeWidth={1.8} />
        <span>{children}</span>
      </div>
      {meta ? <span data-testid={`${testId}-meta`} className="panel-meta">{meta}</span> : null}
    </div>
  );
}

function PipelineStepper({ scenarioId, runState }: { scenarioId: ScenarioId; runState: RunState }) {
  const activeIndex = runState === "approved" ? 5 : runState === "aborted" ? 3 : scenarioId === "clarifying" ? 0 : 2;
  return (
    <div className="pipeline-stepper" data-testid="pipeline-stepper">
      {pipelineSteps.map((step, index) => {
        const complete = index < activeIndex;
        const active = index === activeIndex;
        const blocked = runState === "aborted" && index === 3;
        return (
          <div className={`pipeline-step ${complete ? "is-complete" : ""} ${active ? "is-active" : ""} ${blocked ? "is-blocked" : ""}`} key={step.id} data-testid={`pipeline-step-${step.id}`}>
            <div className="pipeline-step-icon" data-testid={`pipeline-step-${step.id}-icon`}>
              {blocked ? <XCircle size={14} /> : complete ? <Check size={13} /> : active ? <span className="step-spinner" /> : <Circle size={12} />}
            </div>
            <div className="pipeline-step-copy">
              <strong data-testid={`pipeline-step-${step.id}-label`}>{step.label}</strong>
              <span data-testid={`pipeline-step-${step.id}-detail`}>{blocked ? "Blocked" : complete ? "Complete" : active ? (scenarioId === "clarifying" ? "Needs input" : step.detail) : "Pending"}</span>
            </div>
          </div>
        );
      })}
    </div>
  );
}

function ChatMessage({ author, message, timestamp, bot = false, testId }: { author: string; message: string; timestamp: string; bot?: boolean; testId: string }) {
  return (
    <div className={`chat-message ${bot ? "chat-message-bot" : ""}`} data-testid={testId}>
      <div className={`avatar ${bot ? "avatar-bot" : "avatar-human"}`} data-testid={`${testId}-avatar`}>{bot ? <Bot size={13} /> : "D"}</div>
      <div className="chat-message-body">
        <div className="chat-message-meta" data-testid={`${testId}-meta`}><strong>{author}</strong><span>{timestamp}</span></div>
        <p data-testid={`${testId}-text`}>{message}</p>
      </div>
    </div>
  );
}

function TopologyNode({ label, type, state, icon: Icon, className, testId }: { label: string; type: string; state: NodeState; icon: typeof Cloud; className: string; testId: string }) {
  return (
    <div className={`topology-node ${className}`} data-testid={testId}>
      <div className="topology-node-icon"><Icon size={15} /></div>
      <div className="topology-node-copy"><strong data-testid={`${testId}-label`}>{label}</strong><span data-testid={`${testId}-type`}>{type}</span></div>
      <StatusPill state={state} testId={`${testId}-status`}>{state === "healthy" ? "Healthy" : state === "active" ? "Active" : state === "warning" ? "Unapproved" : "Pending"}</StatusPill>
    </div>
  );
}

function TopologyMap({ runState, scenarioId }: { runState: RunState; scenarioId: ScenarioId }) {
  const deployed = runState === "approved";
  const aborted = runState === "aborted";
  return (
    <div className="topology-map" data-testid="topology-map">
      <svg className="topology-lines" viewBox="0 0 640 335" preserveAspectRatio="none" aria-hidden="true">
        <path d="M320 64 V104 M320 140 V174 M320 212 V242 M320 272 H170 M320 272 H480" />
        <path d="M170 272 V302 M480 272 V302" />
        <circle cx="320" cy="104" r="3" /><circle cx="320" cy="174" r="3" /><circle cx="320" cy="242" r="3" />
      </svg>
      <div className="topology-boundary boundary-internet" data-testid="topology-internet-boundary"><span>Internet edge</span></div>
      <div className="topology-boundary boundary-network" data-testid="topology-network-boundary"><span>Network boundary</span></div>
      <TopologyNode label="Internet Gateway" type="edge / ingress" state={deployed ? "active" : aborted ? "warning" : "healthy"} icon={Globe2} className="node-gateway" testId="topology-node-gateway" />
      <TopologyNode label="Application Load Balancer" type="tls listener :443" state={deployed ? "active" : scenarioId === "aws-repair" && !aborted ? "warning" : "healthy"} icon={Layers3} className="node-alb" testId="topology-node-alb" />
      <TopologyNode label="ECS / Fargate" type="web container" state={deployed ? "active" : aborted ? "warning" : "healthy"} icon={Server} className="node-ecs" testId="topology-node-ecs" />
      <TopologyNode label="RDS PostgreSQL" type="private subnet" state={deployed ? "active" : aborted ? "pending" : "healthy"} icon={Database} className="node-rds" testId="topology-node-rds" />
      <TopologyNode label="S3 Assets" type="encrypted bucket" state={deployed ? "active" : "warning"} icon={Cloud} className="node-s3" testId="topology-node-s3" />
      <div className="topology-node topology-node-iam" data-testid="topology-node-iam"><div className="topology-node-icon"><LockKeyhole size={14} /></div><div className="topology-node-copy"><strong>IAM role</strong><span>least privilege</span></div><StatusPill state={deployed ? "active" : "healthy"} testId="topology-node-iam-status">{deployed ? "Enforced" : "Healthy"}</StatusPill></div>
    </div>
  );
}

function DiffPanel({ runState, scenarioId }: { runState: RunState; scenarioId: ScenarioId }) {
  if (scenarioId === "clarifying") {
    return (
      <div className="clarification-panel" data-testid="clarification-panel">
        <div className="clarification-banner" data-testid="clarification-banner"><HelpCircle size={15} /><span>Execution paused · 3 answers required</span></div>
        {[
          "Expected P99 throughput and multi-AZ failover requirements?",
          "Stateless container workload (ECS Fargate) or Serverless (Lambda)?",
          "Compliance boundary (SOC2 Type II / HIPAA / Standard CIS)?",
        ].map((question, index) => (
          <div className="question-row" key={question} data-testid={`clarification-question-${index + 1}`}><span className="question-number">0{index + 1}</span><span>{question}</span><CircleDashed size={14} /></div>
        ))}
        <div className="clarification-footer" data-testid="clarification-footer"><span>AI will resume synthesis after the final answer.</span><ArrowRight size={14} /></div>
      </div>
    );
  }
  if (scenarioId === "multi-cloud") {
    return (
      <div className="scoring-panel" data-testid="multi-cloud-scoring-panel">
        <div className="score-summary" data-testid="multi-cloud-score-summary"><div><span>Recommended</span><strong>AWS</strong></div><div className="score-number"><strong>92.4</strong><span>/ 100</span></div></div>
        <div className="score-table" data-testid="multi-cloud-score-table">
          <div className="score-row score-head"><span>Provider</span><span>Cost / mo</span><span>Security</span><span>SLA</span></div>
          <div className="score-row score-winner"><span><Cloud size={13} /> AWS</span><span>$412</span><span>94 / 100</span><span>99.99%</span></div>
          <div className="score-row"><span><Cloud size={13} /> GCP</span><span>$360</span><span>81 / 100</span><span>99.95%</span></div>
          <div className="score-row"><span><Cloud size={13} /> Azure</span><span>$438</span><span>89 / 100</span><span>99.99%</span></div>
        </div>
        <div className="score-note" data-testid="multi-cloud-score-note"><ShieldCheck size={14} /><span>AWS selected for FedRAMP coverage and IAM governance despite a 14% cost premium.</span></div>
      </div>
    );
  }
  const applied = runState === "approved";
  return (
    <div className="diff-panel" data-testid="policy-diff-panel">
      <div className="diff-file" data-testid="diff-file"><GitCompareArrows size={13} /><span>terraform/modules/alb/security_group.tf</span><span className="diff-file-tag">HCL</span></div>
      <div className="diff-code" data-testid="diff-code">
        <div className="diff-line diff-context"><span>18</span><code>{"  resource \"aws_security_group_rule\" \"https_ingress\" {"}</code></div>
        {!applied ? <div className="diff-line diff-remove" data-testid="diff-remove-line"><span>19</span><code>{"- from_port = 80"}</code></div> : <div className="diff-line diff-add" data-testid="diff-applied-line"><span>19</span><code>{"+ from_port = 443"}</code></div>}
        {!applied ? <div className="diff-line diff-remove"><span>20</span><code>{"- to_port   = 80"}</code></div> : <div className="diff-line diff-add"><span>20</span><code>{"+ to_port   = 443"}</code></div>}
        {!applied ? <div className="diff-line diff-remove"><span>21</span><code>{"- protocol  = \"http\"  # INSECURE"}</code></div> : <div className="diff-line diff-add"><span>21</span><code>{"+ protocol  = \"https\""}</code></div>}
        {applied ? <div className="diff-line diff-add"><span>22</span><code>{"+ ssl_policy = \"ELBSecurityPolicy-TLS13\""}</code></div> : <div className="diff-line diff-add"><span>22</span><code>{"+ redirect  = \"https://$host$request_uri\""}</code></div>}
        <div className="diff-line diff-context"><span>23</span><code>{"  }"}</code></div>
      </div>
      <div className="attempts" data-testid="repair-attempts">
        <div className="attempt-row attempt-fail" data-testid="repair-attempt-one"><span className="attempt-icon"><XCircle size={13} /></span><span><strong>Attempt 1</strong><small>FAIL · ingress on port 80 without ACM binding</small></span><span className="attempt-time">00:08</span></div>
        <div className="attempt-row attempt-pass" data-testid="repair-attempt-two"><span className="attempt-icon"><CheckCircle2 size={13} /></span><span><strong>Attempt 2</strong><small>PASS · port 443 + HTTP-to-HTTPS 301 listener</small></span><span className="attempt-time">00:14</span></div>
      </div>
    </div>
  );
}

function Timeline({ runState, scenarioId }: { runState: RunState; scenarioId: ScenarioId }) {
  const events = runState === "approved"
    ? [["09:42:18", "Human approval signed", "success"], ["09:42:15", "HMAC audit block appended", "success"], ["09:42:09", "Applying AWS changes", "active"], ["09:41:52", "Validation passed", "success"]]
    : runState === "aborted"
      ? [["09:42:21", "Deployment quarantined", "danger"], ["09:42:18", "User requested abort", "danger"], ["09:41:52", "Validation passed", "success"]]
      : scenarioId === "clarifying"
        ? [["09:42:18", "Waiting for clarification", "warning"], ["09:41:58", "Intent confidence 42%", "warning"], ["09:41:52", "Prompt received", "active"]]
        : [["09:42:18", "Approval requested", "warning"], ["09:42:04", "Auto-repair passed", "success"], ["09:41:52", "Policy audit failed", "danger"]];
  return (
    <div className="timeline" data-testid="audit-timeline">
      <div className="sub-tabs" data-testid="audit-tabs"><button className="sub-tab is-selected" data-testid="audit-tab-policy">Policy Audit</button><button className="sub-tab" data-testid="audit-tab-repair">Auto-Repair</button><button className="sub-tab" data-testid="audit-tab-plan">Terraform Plan</button></div>
      <div className="timeline-list">
        {events.map(([time, label, tone], index) => <div className="timeline-event" key={`${time}-${label}`} data-testid={`timeline-event-${index + 1}`}><span className={`timeline-marker timeline-${tone}`} /><div><strong>{label}</strong><span>{time} UTC</span></div></div>)}
      </div>
    </div>
  );
}

function ExecutionLogs({ runState, scenarioId }: { runState: RunState; scenarioId: ScenarioId }) {
  const logs = scenarioId === "clarifying"
    ? ["[09:41:52] Intent received: deploy backend API", "[09:41:53] Confidence score: 0.42", "[09:41:54] PAUSED: architecture inputs required", "[09:41:55] Awaiting 3 clarifying responses..."]
    : scenarioId === "multi-cloud"
      ? ["[09:41:52] Scoring AWS, GCP, Azure candidates...", "[09:41:55] GCP cost advantage detected: -$52/mo", "[09:41:58] AWS compliance coverage: FedRAMP + SOC2", "[09:42:02] SELECTED: AWS · score 92.4"]
      : runState === "approved"
        ? ["[09:42:09] Applying tfsec-approved plan...", "[09:42:12] ALB listener 443 created", "[09:42:15] HMAC audit block signed", "[09:42:18] DEPLOYMENT COMPLETE · health check passed"]
        : runState === "aborted"
          ? ["[09:42:18] User action received: ABORT", "[09:42:19] Rolling back proposed changes...", "[09:42:20] Resources quarantined", "[09:42:21] PIPELINE HALTED · awaiting modification"]
          : ["[09:41:52] Applying tfsec policy evaluation...", "[09:41:56] FAIL: Unencrypted S3 bucket alert.", "[09:42:04] Automatic fixed...", "[09:42:08] Validation PASSED · ready for approval"];
  return (
    <div className="execution-logs" data-testid="execution-logs">
      <div className="logs-toolbar" data-testid="logs-toolbar"><span><Terminal size={13} /> System Execute Logs</span><span className="sim-tag">SIMULATED / ESTIMATED</span><MoreVertical size={14} /></div>
      <div className="logs-body" data-testid="logs-body">{logs.map((log, index) => <div className={`log-line ${log.includes("FAIL") || log.includes("ABORT") ? "log-danger" : log.includes("PASSED") || log.includes("COMPLETE") || log.includes("SELECTED") ? "log-success" : ""}`} key={log} data-testid={`log-line-${index + 1}`}><span>{log.slice(0, 11)}</span>{log.slice(11)}</div>)}</div>
    </div>
  );
}

function ApprovalCard({ runState, scenario, onApprove, onAbort }: { runState: RunState; scenario: Scenario; onApprove: () => void; onAbort: () => void }) {
  const approved = runState === "approved";
  const aborted = runState === "aborted";
  return (
    <section className={`approval-card ${approved ? "approval-approved" : ""} ${aborted ? "approval-aborted" : ""}`} data-testid="approval-card">
      <div className="approval-card-top"><div><span className="eyebrow" data-testid="approval-eyebrow">Active Card · Human-In-The-Loop Approval</span><h2 data-testid="approval-title">{approved ? "APPLIED: Infrastructure is live" : aborted ? "ABORTED: Changes quarantined" : `PROPOSED: ${scenario.id === "multi-cloud" ? "Select AWS deployment" : scenario.id === "clarifying" ? "Resolve architecture inputs" : "Create ALB, ECS service, S3 & CloudFront"}`}</h2></div><StatusPill state={approved ? "approved" : aborted ? "aborted" : "awaiting"} testId="approval-state-pill">{approved ? "Deployed" : aborted ? "Aborted" : "Awaiting review"}</StatusPill></div>
      <p className="approval-description" data-testid="approval-description">{approved ? "The simulated execution finished successfully. Health checks and audit signing are complete." : aborted ? "The proposed plan was stopped before execution. Modify the prompt or rerun the scenario to continue." : scenario.description}</p>
      <div className="approval-metrics" data-testid="approval-metrics"><span><strong>Budget check</strong><em className="metric-good">Projected $78.40/mo</em></span><span><strong>Security audit</strong><em className={approved ? "metric-good" : "metric-warn"}>{approved ? "Policy compliant" : "Overrides required"}</em></span></div>
      <div className="approval-actions" data-testid="approval-actions">
        <Button className="approve-button" data-testid="approve-changes-btn" onClick={onApprove} disabled={approved || aborted}><CheckCircle2 size={14} />{approved ? "Changes Applied" : "Approve Applied Changes"}</Button>
        <Button variant="outline" className="abort-button" data-testid="abort-changes-btn" onClick={onAbort} disabled={approved || aborted}><XCircle size={14} />{aborted ? "Plan Aborted" : "Modify / Abort"}</Button>
      </div>
      <div className="approval-footnote" data-testid="approval-footnote">{approved ? "Execution verified · 6 resources healthy" : aborted ? "Awaiting prompt modification" : "Awaiting approval for pipeline state"}</div>
    </section>
  );
}

export default function Home() {
  const [scenarioId, setScenarioId] = useState<ScenarioId>("aws-repair");
  const [runState, setRunState] = useState<RunState>("awaiting");
  const [topologyView, setTopologyView] = useState<"topology" | "visual">("topology");
  const { isSuccess: apiReady } = useQuery({ queryKey: ["status"], queryFn: fetchStatusChecks, retry: false });
  const scenario = scenarios[scenarioId];

  const selectScenario = (nextId: ScenarioId) => {
    setScenarioId(nextId);
    setRunState("awaiting");
    toast.info(`Loaded ${scenarios[nextId].shortTitle}`, { description: "Simulation state reset to approval gate." });
  };

  const approve = () => {
    if (runState !== "awaiting") return;
    setRunState("approved");
    toast.success("Applied changes approved", { description: "Simulated deployment is now running health checks." });
  };

  const abort = () => {
    if (runState !== "awaiting") return;
    setRunState("aborted");
    toast.error("Pipeline halted", { description: "The proposed infrastructure has been quarantined." });
  };

  const rerun = () => {
    setRunState("awaiting");
    toast.info("Scenario re-run", { description: "Validation gate is ready for a fresh approval decision." });
  };

  return (
    <div className="cloudops-app" data-testid="cloudops-app">
      <aside className="nav-rail" data-testid="nav-rail">
        <div className="rail-brand" data-testid="rail-brand"><Cloud size={17} /></div>
        <nav className="rail-nav" aria-label="Primary navigation" data-testid="primary-navigation">
          {[{ icon: Menu, label: "Dashboard", id: "dashboard" }, { icon: Layers3, label: "Pipelines", id: "pipelines" }, { icon: Network, label: "Topology", id: "topology" }, { icon: ScrollText, label: "Audit & Logs", id: "audit-logs" }, { icon: Settings, label: "Settings", id: "settings" }].map(({ icon: Icon, label, id }, index) => <button className={`rail-button ${index === 0 ? "is-active" : ""}`} key={id} aria-label={label} data-testid={`nav-${id}`}><Icon size={16} /><span>{label}</span></button>)}
        </nav>
        <div className="rail-bottom"><button className="rail-button" aria-label="Sign out" data-testid="nav-sign-out"><UserRound size={16} /><span>Profile</span></button></div>
      </aside>

      <main className="workspace" data-testid="workspace">
        <header className="top-bar" data-testid="top-bar">
          <div className="brand-lockup" data-testid="brand-lockup"><div className="brand-symbol"><Zap size={16} fill="currentColor" /></div><div><strong data-testid="brand-title">CloudOps AI Automation Platform</strong><span data-testid="brand-subtitle">Mission control · infrastructure intelligence</span></div></div>
          <div className="top-bar-spacer" />
          <div className="environment-control" data-testid="environment-control"><span className="top-label">Environment</span><strong data-testid="environment-name">stg-env-west</strong><ChevronDown size={12} /></div>
          <div className="live-status" data-testid="live-status"><span className="live-dot" />{apiReady ? "Live" : "Simulated"}</div>
          <div className="budget-cap" data-testid="budget-cap"><span>Estimated Budget Cap</span><strong>$100/mo</strong></div>
          <button className="top-icon-button" aria-label="Search" data-testid="top-search-button"><Search size={15} /></button>
          <button className="top-icon-button" aria-label="Help" data-testid="top-help-button"><HelpCircle size={15} /></button>
          <button className="profile-button" aria-label="User profile" data-testid="user-profile-button"><span className="profile-avatar">D</span><ChevronDown size={12} /></button>
        </header>

        <PipelineStepper scenarioId={scenarioId} runState={runState} />

        <div className="dashboard-grid" data-testid="dashboard-grid">
          <section className="panel left-panel" data-testid="ai-collaboration-panel">
            <PanelTitle icon={Bot} meta="35%" testId="ai-panel-heading">AI Collaboration & Chat</PanelTitle>
            <div className="scenario-bar" data-testid="scenario-bar"><span className="scenario-icon"><Bot size={13} /></span><span data-testid="scenario-bar-label">AI Agent</span><Volume2 size={13} /><MoreVertical size={14} /></div>
            <div className="chat-stream" data-testid="chat-stream">
              <ChatMessage author="You" timestamp="09:41:50" message={scenario.prompt} testId="chat-user-message" />
              <ChatMessage author="Devin" timestamp="09:41:52" message={scenario.description} bot testId="chat-agent-message" />
              {scenarioId === "clarifying" ? <ChatMessage author="Devin" timestamp="09:41:54" message="Before I propose a target architecture, I need three inputs to keep this deployment within your reliability and compliance envelope." bot testId="chat-clarifying-message" /> : <ChatMessage author="Devin" timestamp="09:42:08" message={scenarioId === "multi-cloud" ? "AWS is the recommended target. The score favors governance coverage over the lowest monthly estimate." : "I found a policy violation, repaired the ingress rule, and re-ran validation. The plan is ready for your approval."} bot testId="chat-resolution-message" />}
            </div>
            <div className="impact-card" data-testid="impact-card"><div className="impact-header"><span>Proposed impact</span><span className="sim-tag">SIMULATED / ESTIMATED</span></div><div className="impact-metrics"><div data-testid="impact-resources"><strong>{scenarioId === "clarifying" ? "—" : "6"}</strong><span>Resources</span></div><div data-testid="impact-cost"><strong>{scenarioId === "multi-cloud" ? "$412" : "$78.40"}</strong><span>Est. monthly</span></div><div data-testid="impact-risk"><strong className={runState === "approved" ? "text-success" : "text-warn"}>{runState === "approved" ? "Low" : scenarioId === "clarifying" ? "Open" : "Medium"}</strong><span>Risk level</span></div></div></div>
            <div className="prompt-input" data-testid="prompt-input"><span>Ask the agent to modify the proposal…</span><Button variant="ghost" size="icon-xs" aria-label="Send prompt" data-testid="send-prompt-button"><ArrowRight size={13} /></Button></div>
          </section>

          <section className="panel center-panel" data-testid="architecture-panel">
            <PanelTitle icon={Network} meta="35%" testId="architecture-panel-heading">Architectural State</PanelTitle>
            <div className="view-tabs" data-testid="architecture-view-tabs"><button className={`view-tab ${topologyView === "topology" ? "is-active" : ""}`} onClick={() => setTopologyView("topology")} data-testid="topology-map-tab">Topology Map</button><button className={`view-tab ${topologyView === "visual" ? "is-active" : ""}`} onClick={() => setTopologyView("visual")} data-testid="visual-diagram-tab">Visual Diagram</button><span className="view-tools"><button aria-label="Zoom out" data-testid="zoom-out-button"><Search size={13} /></button><button aria-label="Zoom in" data-testid="zoom-in-button"><Search size={13} /></button><button aria-label="Fit diagram" data-testid="fit-diagram-button"><Maximize2 size={13} /></button></span></div>
            {topologyView === "topology" ? <TopologyMap runState={runState} scenarioId={scenarioId} /> : <div className="visual-diagram" data-testid="visual-diagram"><div className="visual-orbit orbit-one" /><div className="visual-orbit orbit-two" /><div className="visual-core"><GitCompareArrows size={22} /><span>Policy-aware plan</span><strong>{runState === "approved" ? "DEPLOYED" : runState === "aborted" ? "QUARANTINED" : "DRAFT"}</strong></div><span className="visual-label visual-label-a">Edge</span><span className="visual-label visual-label-b">Compute</span><span className="visual-label visual-label-c">Data</span></div>}
            <div className="center-divider" />
            <div className="validation-heading" data-testid="validation-heading"><div><PanelTitle icon={ShieldCheck} meta="" testId="validation-panel-heading">Validation Checks & Diff</PanelTitle></div><span className="sim-tag">SIMULATED / ESTIMATED</span><MoreVertical size={14} /></div>
            <DiffPanel runState={runState} scenarioId={scenarioId} />
          </section>

          <section className="panel right-panel" data-testid="deployment-panel">
            <PanelTitle icon={Terminal} meta="30%" testId="deployment-panel-heading">Deployment Terminal & Timeline</PanelTitle>
            <ApprovalCard runState={runState} scenario={scenario} onApprove={approve} onAbort={abort} />
            <div className="right-lower-grid"><Timeline runState={runState} scenarioId={scenarioId} /><ExecutionLogs runState={runState} scenarioId={scenarioId} /></div>
          </section>
        </div>

        <div className="bottom-controls" data-testid="bottom-controls">
          <div className="scenario-select-wrap" data-testid="scenario-selector-wrap"><Play size={13} fill="currentColor" /><span className="bottom-label">Run Demo Scenario</span><select value={scenarioId} onChange={(event) => selectScenario(event.target.value as ScenarioId)} data-testid="run-demo-scenario-select" aria-label="Run demo scenario">{scenarioOptions.map((option) => <option key={option.id} value={option.id}>{option.label}</option>)}</select><ChevronDown size={13} /></div>
          <Button variant="ghost" size="sm" className="rerun-button" onClick={rerun} data-testid="rerun-scenario-button"><RotateCcw size={13} /> Re-run scenario</Button>
          <span className="bottom-spacer" /><span className="bottom-hint" data-testid="keyboard-hint"><span>⌘</span> + <span>↵</span> to run</span><button className="bottom-icon" aria-label="Activity" data-testid="bottom-activity-button"><Activity size={14} /></button><button className="bottom-icon" aria-label="Help" data-testid="bottom-help-button"><HelpCircle size={14} /></button>
        </div>
      </main>
      <Toaster richColors />
    </div>
  );
}