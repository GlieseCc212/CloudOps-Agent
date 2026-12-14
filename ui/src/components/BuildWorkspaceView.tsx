import { useEffect, useMemo, useRef, useState } from "react";
import {
  Activity,
  ArrowLeft,
  ArrowRight,
  Bot,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Copy,
  FileCode2,
  Folder,
  FolderOpen,
  Globe2,
  Loader2,
  Play,
  RefreshCw,
  Rocket,
  Square,
  Terminal,
  XCircle,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import type {
  LiveHealthModel,
  RunResponse,
  SandboxFileModel,
  SandboxStreamEvent,
  SandboxTerminalLineModel,
} from "@/lib/types";

export interface LiveStreamStep {
  id: string;
  label: string;
  status: "running" | "done" | "error";
  timestamp: string;
}

interface BuildWorkspaceViewProps {
  run: RunResponse | null;
  liveHealth: LiveHealthModel | undefined;
  isStreaming: boolean;
  isBusy: boolean;
  streamSteps: LiveStreamStep[];
  streamTerminal: SandboxTerminalLineModel[];
  streamFiles: SandboxFileModel[];
  streamWorkspace: string | null;
  streamAppTitle: string | null;
  previewNonce: number;
  promptText: string;
  promptMode: "build_modify" | "chat" | "new";
  onChangePromptText: (value: string) => void;
  onChangePromptMode: (mode: "build_modify" | "chat" | "new") => void;
  onSubmitPrompt: () => void;
  onBackToArchitecture: () => void;
  onStartLiveBuild: () => void;
  onStartApp: () => void;
  onStopApp: () => void;
  onReloadPreview: () => void;
  onApplyStreamEvent?: (ev: SandboxStreamEvent) => void;
}

export function BuildWorkspaceView({
  run,
  liveHealth,
  isStreaming,
  isBusy,
  streamSteps,
  streamTerminal,
  streamFiles,
  streamWorkspace,
  streamAppTitle,
  previewNonce,
  promptText,
  promptMode,
  onChangePromptText,
  onChangePromptMode,
  onSubmitPrompt,
  onBackToArchitecture,
  onStartLiveBuild,
  onStartApp,
  onStopApp,
  onReloadPreview,
}: BuildWorkspaceViewProps) {
  const [centerMode, setCenterMode] = useState<"split" | "browser" | "files">("split");
  const [expandedFolders, setExpandedFolders] = useState<{ sandbox: boolean; terraform: boolean }>({
    sandbox: true,
    terraform: false,
  });
  const [selectedFile, setSelectedFile] = useState<{ folder: "sandbox" | "terraform"; name: string }>({
    folder: "sandbox",
    name: "app.py",
  });
  const [copiedFile, setCopiedFile] = useState<string | null>(null);

  const chatEndRef = useRef<HTMLDivElement | null>(null);
  const terminalEndRef = useRef<HTMLDivElement | null>(null);

  const sandbox = run?.sandbox_app ?? null;
  const activeFiles = useMemo(
    () => (streamFiles.length > 0 ? streamFiles : sandbox?.files ?? []),
    [streamFiles, sandbox?.files]
  );
  const activeTerminal = streamTerminal.length > 0 ? streamTerminal : sandbox?.terminal ?? [];
  const activeWorkspace = streamWorkspace ?? sandbox?.workspace ?? (run ? `generated_apps/${run.run_id.slice(0, 8)}` : null);
  const workspaceFolderName = activeWorkspace ? activeWorkspace.split("/").filter(Boolean).pop() ?? activeWorkspace : "workspace";
  const terraformFiles = useMemo(
    () => (run?.terraform.unlocked ? run.terraform.files : []),
    [run?.terraform.unlocked, run?.terraform.files]
  );

  const activeFileContent = useMemo(() => {
    if (selectedFile.folder === "terraform") {
      return terraformFiles.find((f) => f.filename === selectedFile.name)?.content ?? terraformFiles[0]?.content ?? "";
    }
    return activeFiles.find((f) => f.filename === selectedFile.name)?.content ?? activeFiles[0]?.content ?? "";
  }, [activeFiles, selectedFile, terraformFiles]);

  const activeFileLabel =
    selectedFile.folder === "terraform"
      ? `terraform/${selectedFile.name}`
      : `generated_apps/${workspaceFolderName}/${selectedFile.name}`;

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [run?.chat_messages.length, streamSteps.length]);

  useEffect(() => {
    terminalEndRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [activeTerminal.length, isStreaming]);

  const health = liveHealth ?? sandbox?.live_health ?? null;
  const previewUrl = sandbox?.preview_url ?? null;
  const canBuild = Boolean(run?.approvals.architecture_approved);

  const handleCopyCode = () => {
    if (!activeFileContent) return;
    navigator.clipboard?.writeText(activeFileContent);
    setCopiedFile(activeFileLabel);
    setTimeout(() => setCopiedFile(null), 1400);
  };

  return (
    <div className="devin-workspace" data-testid="devin-build-workspace">
      {/* Left Column: Agent Chat + Streaming Build Steps + Prompt */}
      <section className="panel ws-col ws-chat-col" data-testid="ws-chat-panel">
        <div className="panel-heading">
          <span className="panel-heading-title">
            <Bot size={13} />
            Agent Build Session
          </span>
          <button
            type="button"
            onClick={onBackToArchitecture}
            className="text-[10px] font-mono text-sky-300 hover:text-sky-200 inline-flex items-center gap-1 cursor-pointer"
            data-testid="back-to-arch-btn"
          >
            <ArrowLeft size={11} />
            Architecture Plan
          </button>
        </div>

        <div className="px-2.5 py-2 border-b border-slate-800 bg-slate-950/60 flex items-center justify-between gap-2">
          <div className="min-w-0">
            <div className="text-[11px] font-semibold text-slate-100 truncate">
              {streamAppTitle ?? sandbox?.app_title ?? run?.spec.application ?? "Sandbox Build Studio"}
            </div>
            <div className="text-[9px] font-mono text-slate-400 truncate">
              {run
                ? `${run.recommendation?.provider ?? "Cloud"} · $${run.recommendation?.monthly_cost_usd.toFixed(2) ?? "0.00"}/mo · Run ${run.run_id.slice(0, 8)}`
                : "Submit a prompt below to design & build an app"}
            </div>
          </div>
          {canBuild && !sandbox && !isStreaming ? (
            <Button
              type="button"
              size="xs"
              disabled={isBusy}
              onClick={onStartLiveBuild}
              className="bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold shrink-0"
              data-testid="ws-start-build-btn"
            >
              <Rocket size={11} />
              Start Live Build
            </Button>
          ) : canBuild && sandbox ? (
            <Button
              type="button"
              size="xs"
              variant="outline"
              disabled={isBusy || isStreaming}
              onClick={onStartLiveBuild}
              className="shrink-0"
              data-testid="ws-rebuild-btn"
            >
              <RefreshCw size={11} />
              Rebuild
            </Button>
          ) : null}
        </div>

        <div className="ws-scroll-feed" data-testid="ws-chat-feed">
          {!run ? (
            <div className="p-3 m-2 rounded border border-slate-800 bg-slate-900/70 text-[11px] text-slate-300 leading-relaxed">
              Describe what you want to build below—or switch to <strong>Architecture Plan</strong> first to compare AWS/Azure/GCP, inspect security fixes, and approve your blueprint before building here.
            </div>
          ) : (
            <>
              {run.chat_messages.map((msg) => (
                <div key={msg.id} className={`chat-message ${msg.role === "agent" ? "chat-message-bot" : ""}`}>
                  <div className={`avatar ${msg.role === "agent" ? "avatar-bot" : "avatar-human"}`}>
                    {msg.role === "agent" ? <Bot size={12} /> : "U"}
                  </div>
                  <div className="chat-message-body">
                    <div className="chat-message-meta">
                      <strong>{msg.author}</strong>
                      <span>{msg.timestamp} UTC</span>
                    </div>
                    <p>{msg.message}</p>
                  </div>
                </div>
              ))}

              {streamSteps.length > 0 ? (
                <div
                  className="rounded border border-sky-500/30 bg-slate-950/85 p-2.5 space-y-1.5"
                  data-testid="ws-live-steps"
                >
                  <div className="flex items-center justify-between text-[10px] font-mono text-sky-300">
                    <span className="inline-flex items-center gap-1.5 font-semibold">
                      {isStreaming ? <Loader2 size={11} className="animate-spin" /> : <CheckCircle2 size={11} className="text-emerald-400" />}
                      {isStreaming ? "Agent Executing in Sandbox..." : "Latest Sandbox Execution Trace"}
                    </span>
                    <span>{streamSteps.filter((s) => s.status === "done").length}/{streamSteps.length}</span>
                  </div>
                  <div className="space-y-1">
                    {streamSteps.map((step) => (
                      <div key={step.id} className="flex items-start gap-2 text-[10px] font-mono">
                        {step.status === "running" ? (
                          <Loader2 size={11} className="text-amber-400 animate-spin mt-0.5 shrink-0" />
                        ) : step.status === "error" ? (
                          <XCircle size={11} className="text-red-400 mt-0.5 shrink-0" />
                        ) : (
                          <CheckCircle2 size={11} className="text-emerald-400 mt-0.5 shrink-0" />
                        )}
                        <span className={step.status === "running" ? "text-amber-200" : "text-slate-300"}>
                          {step.label}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              ) : null}

              {canBuild && !sandbox && !isStreaming && streamSteps.length === 0 ? (
                <div className="rounded border border-emerald-500/30 bg-emerald-950/20 p-3 space-y-2">
                  <div className="text-[11px] font-semibold text-emerald-300">
                    Architecture approved — ready to build your live app
                  </div>
                  <p className="text-[10px] text-slate-300 leading-relaxed">
                    Click <strong>Start Live Build</strong> to watch CloudOps-Agent create the folder, write code, run <code className="text-sky-300">py_compile</code> and <code className="text-sky-300">pytest</code> in the terminal, and open the live app browser.
                  </p>
                  <Button
                    type="button"
                    size="xs"
                    disabled={isBusy}
                    onClick={onStartLiveBuild}
                    className="bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold"
                  >
                    <Play size={11} />
                    Approve Deployment & Start Building
                  </Button>
                </div>
              ) : null}
            </>
          )}
          <div ref={chatEndRef} />
        </div>

        <div className="prompt-box-wrap ws-prompt-box" data-testid="ws-prompt-box">
          <div className="prompt-mode-row">
            <div className="prompt-mode-tabs">
              <button
                type="button"
                className={`prompt-mode-pill ${promptMode === "build_modify" ? "is-active" : ""}`}
                onClick={() => onChangePromptMode("build_modify")}
                data-testid="ws-mode-modify"
              >
                {sandbox ? "Modify App" : "Build / Feature"}
              </button>
              <button
                type="button"
                className={`prompt-mode-pill ${promptMode === "chat" ? "is-active" : ""}`}
                onClick={() => onChangePromptMode("chat")}
                data-testid="ws-mode-chat"
              >
                Ask AI
              </button>
              <button
                type="button"
                className={`prompt-mode-pill ${promptMode === "new" ? "is-active" : ""}`}
                onClick={() => onChangePromptMode("new")}
                data-testid="ws-mode-new"
              >
                New App
              </button>
            </div>
            <span className="text-[9px] font-mono text-slate-500">⌘ + ↵</span>
          </div>
          <div className="prompt-input-row">
            <textarea
              className="prompt-textarea"
              data-testid="ws-prompt-textarea"
              placeholder={
                promptMode === "chat"
                  ? "Ask Gemini about the generated code, architecture, or logs..."
                  : promptMode === "new"
                    ? "Describe a new app to plan & build from scratch..."
                    : sandbox
                      ? "Tell the agent what to add or fix (e.g. Add a streak counter & dark/light toggle)..."
                      : "Enter any extra feature request or click Start Live Build..."
              }
              value={promptText}
              onChange={(e) => onChangePromptText(e.target.value)}
              onKeyDown={(e) => {
                if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
                  e.preventDefault();
                  onSubmitPrompt();
                }
              }}
            />
            <Button
              type="button"
              variant="default"
              size="icon-xs"
              aria-label="Send build instruction"
              data-testid="ws-send-prompt-btn"
              disabled={isBusy || isStreaming}
              onClick={onSubmitPrompt}
            >
              {isStreaming ? <Loader2 size={13} className="animate-spin" /> : <ArrowRight size={13} />}
            </Button>
          </div>
        </div>
      </section>

      {/* Center Column: Folders + Code Viewer + Live Browser */}
      <section className="panel ws-col ws-studio-col" data-testid="ws-studio-panel">
        <div className="view-tabs gap-1 pr-2 overflow-x-auto whitespace-nowrap">
          <button
            type="button"
            className={`view-tab shrink-0 ${centerMode === "split" ? "is-active" : ""}`}
            onClick={() => setCenterMode("split")}
            data-testid="ws-layout-split"
          >
            Folders + Browser
          </button>
          <button
            type="button"
            className={`view-tab shrink-0 ${centerMode === "files" ? "is-active" : ""}`}
            onClick={() => setCenterMode("files")}
            data-testid="ws-layout-files"
          >
            Files ({activeFiles.length})
          </button>
          <button
            type="button"
            className={`view-tab shrink-0 ${centerMode === "browser" ? "is-active" : ""}`}
            onClick={() => setCenterMode("browser")}
            data-testid="ws-layout-browser"
          >
            Browser {sandbox?.status === "RUNNING" ? "●" : ""}
          </button>
          <span className="ml-auto flex items-center text-[9px] font-mono text-slate-400 truncate max-w-[120px]">
            /{workspaceFolderName.slice(0, 8)}
          </span>
        </div>

        {/* Folders + File Viewer Pane */}
        {centerMode !== "browser" ? (
          <div
            className={`ws-explorer-split ${centerMode === "files" ? "flex-1" : "h-[46%]"}`}
            data-testid="ws-folder-section"
          >
            <div className="ws-folder-tree" data-testid="ws-folder-tree">
              <div className="px-2 py-1.5 border-b border-slate-800 text-[9px] font-mono uppercase tracking-wider text-slate-400">
                Explorer
              </div>
              <div className="p-1.5 space-y-1 text-[10px] font-mono overflow-y-auto flex-1">
                <button
                  type="button"
                  onClick={() => setExpandedFolders((f) => ({ ...f, sandbox: !f.sandbox }))}
                  className="w-full flex items-center gap-1 px-1 py-0.5 rounded hover:bg-slate-800/70 text-slate-200 cursor-pointer text-left"
                >
                  {expandedFolders.sandbox ? <ChevronDown size={11} /> : <ChevronRight size={11} />}
                  {expandedFolders.sandbox ? (
                    <FolderOpen size={12} className="text-sky-400 shrink-0" />
                  ) : (
                    <Folder size={12} className="text-sky-400 shrink-0" />
                  )}
                  <span className="truncate">{workspaceFolderName}/</span>
                </button>
                {expandedFolders.sandbox ? (
                  <div className="pl-3.5 space-y-0.5">
                    {activeFiles.length === 0 ? (
                      <div className="text-[9px] text-slate-500 px-1 py-1">Waiting for files...</div>
                    ) : (
                      activeFiles.map((file) => {
                        const active =
                          selectedFile.folder === "sandbox" && selectedFile.name === file.filename;
                        return (
                          <button
                            key={file.filename}
                            type="button"
                            onClick={() => setSelectedFile({ folder: "sandbox", name: file.filename })}
                            data-testid={`ws-tree-file-${file.filename}`}
                            className={`w-full flex items-center gap-1.5 px-1.5 py-0.5 rounded text-left cursor-pointer ${
                              active
                                ? "bg-sky-500/15 text-sky-200 border border-sky-500/30"
                                : "text-slate-300 hover:bg-slate-800/60 border border-transparent"
                            }`}
                          >
                            <FileCode2 size={11} className="text-slate-400 shrink-0" />
                            <span className="truncate">{file.filename}</span>
                          </button>
                        );
                      })
                    )}
                  </div>
                ) : null}

                {terraformFiles.length > 0 ? (
                  <div className="pt-1">
                    <button
                      type="button"
                      onClick={() => setExpandedFolders((f) => ({ ...f, terraform: !f.terraform }))}
                      className="w-full flex items-center gap-1 px-1 py-0.5 rounded hover:bg-slate-800/70 text-slate-300 cursor-pointer text-left"
                    >
                      {expandedFolders.terraform ? <ChevronDown size={11} /> : <ChevronRight size={11} />}
                      {expandedFolders.terraform ? (
                        <FolderOpen size={12} className="text-emerald-400 shrink-0" />
                      ) : (
                        <Folder size={12} className="text-emerald-400 shrink-0" />
                      )}
                      <span className="truncate">terraform/</span>
                    </button>
                    {expandedFolders.terraform ? (
                      <div className="pl-3.5 space-y-0.5">
                        {terraformFiles.map((file) => {
                          const active =
                            selectedFile.folder === "terraform" && selectedFile.name === file.filename;
                          return (
                            <button
                              key={file.filename}
                              type="button"
                              onClick={() => setSelectedFile({ folder: "terraform", name: file.filename })}
                              className={`w-full flex items-center gap-1.5 px-1.5 py-0.5 rounded text-left cursor-pointer ${
                                active
                                  ? "bg-emerald-500/15 text-emerald-200 border border-emerald-500/30"
                                  : "text-slate-400 hover:bg-slate-800/60 border border-transparent"
                              }`}
                            >
                              <FileCode2 size={11} className="shrink-0" />
                              <span className="truncate">{file.filename}</span>
                            </button>
                          );
                        })}
                      </div>
                    ) : null}
                  </div>
                ) : null}
              </div>
            </div>

            <div className="ws-code-pane" data-testid="ws-code-viewer">
              <div className="flex items-center justify-between gap-2 px-2.5 py-1 border-b border-slate-800 bg-slate-950/60 text-[10px] font-mono text-slate-300">
                <span className="truncate min-w-0 flex-1" title={activeFileLabel}>
                  {selectedFile.folder === "terraform"
                    ? `terraform/${selectedFile.name}`
                    : `${workspaceFolderName.slice(0, 8)}/${selectedFile.name}`}
                </span>
                <button
                  type="button"
                  onClick={handleCopyCode}
                  disabled={!activeFileContent}
                  className="inline-flex items-center gap-1 text-[9px] text-slate-400 hover:text-slate-200 cursor-pointer disabled:opacity-40 shrink-0"
                >
                  <Copy size={10} />
                  {copiedFile === activeFileLabel ? "Copied" : "Copy"}
                </button>
              </div>
              <pre className="ws-code-pre">
                {activeFileContent || "// Generated file contents will stream here live..."}
              </pre>
            </div>
          </div>
        ) : null}

        {/* Live App Browser Pane */}
        {centerMode !== "files" ? (
          <div
            className={`ws-browser-pane ${centerMode === "browser" ? "flex-1" : "flex-1 border-t border-slate-800"}`}
            data-testid="ws-browser-section"
          >
            <div className="flex items-center gap-2 px-2.5 py-1.5 border-b border-slate-800 bg-slate-950/90 text-[10px] font-mono">
              <Globe2 size={12} className="text-sky-400 shrink-0" />
              <span
                className={`px-1.5 py-0.5 rounded shrink-0 ${
                  sandbox?.status === "RUNNING"
                    ? "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30"
                    : "bg-slate-800 text-slate-400 border border-slate-700"
                }`}
              >
                {sandbox?.status === "RUNNING" ? `LIVE ${health?.http_status ?? 200}` : sandbox?.status ?? "IDLE"}
              </span>
              <span className="flex-1 truncate px-2 py-0.5 rounded bg-slate-900 border border-slate-800 text-slate-300">
                {previewUrl ?? "http://127.0.0.1:<sandbox-port>/"}
              </span>
              <button
                type="button"
                onClick={onReloadPreview}
                disabled={!previewUrl}
                className="px-1.5 py-0.5 rounded border border-slate-700 hover:border-sky-500 text-slate-300 cursor-pointer disabled:opacity-40"
                data-testid="ws-browser-reload-btn"
              >
                Reload
              </button>
              {sandbox?.status === "RUNNING" ? (
                <button
                  type="button"
                  onClick={onStopApp}
                  disabled={isBusy}
                  className="px-1.5 py-0.5 rounded border border-red-500/40 text-red-300 hover:bg-red-500/10 cursor-pointer"
                  data-testid="ws-browser-stop-btn"
                >
                  Stop
                </button>
              ) : sandbox ? (
                <button
                  type="button"
                  onClick={onStartApp}
                  disabled={isBusy}
                  className="px-1.5 py-0.5 rounded border border-emerald-500/40 text-emerald-300 hover:bg-emerald-500/10 cursor-pointer"
                  data-testid="ws-browser-start-btn"
                >
                  Start
                </button>
              ) : null}
              {previewUrl ? (
                <a
                  href={previewUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="text-sky-300 hover:underline px-1.5 shrink-0"
                >
                  Open ↗
                </a>
              ) : null}
            </div>

            {previewUrl && sandbox?.status === "RUNNING" ? (
              <iframe
                key={`${previewUrl}-${previewNonce}`}
                src={previewUrl}
                title={sandbox.app_title}
                className="w-full flex-1 border-0 bg-[#0b1120]"
                data-testid="ws-live-iframe"
              />
            ) : (
              <div className="flex-1 flex flex-col items-center justify-center gap-2 p-4 text-center text-xs text-slate-400 bg-[#0b1120]">
                {isStreaming ? (
                  <>
                    <Loader2 size={20} className="text-sky-400 animate-spin" />
                    <span className="text-slate-300">Building app & booting preview server in sandbox...</span>
                  </>
                ) : (
                  <>
                    <Globe2 size={20} className="text-slate-500" />
                    <span>
                      {sandbox?.status === "STOPPED"
                        ? "Sandbox server is stopped. Click Start to relaunch live preview."
                        : "Start the sandbox build to preview your live running application here."}
                    </span>
                  </>
                )}
              </div>
            )}
          </div>
        ) : null}
      </section>

      {/* Right Column: Real-Time Terminal + Live Post-Deploy Health Monitor */}
      <section className="panel ws-col ws-terminal-col" data-testid="ws-terminal-panel">
        <div className="panel-heading">
          <span className="panel-heading-title">
            <Terminal size={13} />
            Sandbox Terminal ({activeTerminal.length})
          </span>
          <span className="panel-meta">
            {isStreaming ? "EXECUTING LIVE..." : sandbox ? `SANDBOX · ${sandbox.status}` : "zsh · idle"}
          </span>
        </div>

        <div className="ws-terminal-stream" data-testid="ws-terminal-stream">
          {activeTerminal.length === 0 && !isStreaming ? (
            <div className="text-[10px] font-mono text-slate-500">
              $ # Waiting for build execution. Commands (`mkdir`, `pip`, `py_compile`, `pytest`, `uvicorn`) will stream live here...
            </div>
          ) : (
            activeTerminal.map((entry, idx) => (
              <div key={`${entry.timestamp}-${idx}`} className="border-b border-slate-800/80 pb-2">
                <div className="flex items-center justify-between gap-2 text-[10px] font-mono">
                  <span className="text-sky-300 break-all">
                    <span className="text-emerald-400">$</span> {entry.command}
                  </span>
                  <span className={`shrink-0 ${entry.exit_code === 0 ? "text-emerald-400" : "text-red-400"}`}>
                    exit {entry.exit_code}
                  </span>
                </div>
                {entry.output ? (
                  <pre className="whitespace-pre-wrap text-[9px] font-mono text-slate-300 mt-1 leading-relaxed">
                    {entry.output}
                  </pre>
                ) : null}
              </div>
            ))
          )}
          {isStreaming ? (
            <div className="flex items-center gap-2 text-[10px] font-mono text-amber-300 pt-1">
              <Loader2 size={11} className="animate-spin" />
              <span>
                {streamSteps.find((s) => s.status === "running")?.label ?? "Running command in sandbox..."}
              </span>
            </div>
          ) : null}
          <div ref={terminalEndRef} />
        </div>

        <div className="ws-health-box" data-testid="ws-health-monitor">
          <div className="flex items-center justify-between gap-2 pb-1.5 border-b border-slate-800">
            <span className="inline-flex items-center gap-1.5 text-[10px] font-semibold text-slate-200">
              <Activity size={12} className="text-emerald-400" />
              Live Health Monitor
            </span>
            <span
              className={`px-1.5 py-0.5 rounded font-mono text-[9px] border ${
                health?.alive
                  ? "bg-emerald-500/15 border-emerald-500/35 text-emerald-300"
                  : "bg-red-500/15 border-red-500/35 text-red-300"
              }`}
              data-testid="ws-health-pill"
            >
              {health?.alive ? `HTTP ${health.http_status} · ${health.latency_ms ?? 0}ms` : "DOWN"}
            </span>
          </div>
          <div className="text-[9px] font-mono text-slate-400 py-1.5 space-y-1">
            <div>
              {health
                ? `${health.message} · PID ${health.pid ?? "—"} · ${health.checked_at} UTC`
                : "Health probes start automatically once the sandbox server boots."}
            </div>
            {health?.recent_logs && health.recent_logs.length > 0 ? (
              <pre className="whitespace-pre-wrap bg-slate-950/80 border border-slate-800 rounded p-1.5 text-[8.5px] text-slate-300 max-h-16 overflow-y-auto">
                {health.recent_logs.slice(-4).join("\n")}
              </pre>
            ) : null}
          </div>
          {sandbox ? (
            <div className="flex gap-2 pt-1">
              <Button
                type="button"
                size="xs"
                variant="outline"
                disabled={isBusy || isStreaming || sandbox.status === "RUNNING"}
                onClick={onStartApp}
                className="flex-1"
                data-testid="ws-monitor-start-btn"
              >
                <Play size={10} />
                {sandbox.status === "RUNNING" ? "Running" : "Start App"}
              </Button>
              <Button
                type="button"
                size="xs"
                variant="outline"
                disabled={isBusy || isStreaming}
                onClick={sandbox.status === "RUNNING" ? onStartApp : onStartLiveBuild}
                className="flex-1"
                data-testid="ws-monitor-restart-btn"
              >
                <RefreshCw size={10} />
                Restart
              </Button>
              <Button
                type="button"
                size="xs"
                variant="outline"
                disabled={isBusy || isStreaming || sandbox.status !== "RUNNING"}
                onClick={onStopApp}
                className="flex-1 text-red-300 border-red-500/40 hover:bg-red-500/10"
                data-testid="ws-monitor-stop-btn"
              >
                <Square size={10} />
                Stop App
              </Button>
            </div>
          ) : null}
        </div>
      </section>
    </div>
  );
}
