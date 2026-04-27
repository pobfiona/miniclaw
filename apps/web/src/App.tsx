import { ChangeEvent, FormEvent, useEffect, useRef, useState } from "react";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8787/api";

type Project = {
  id: string;
  name: string;
  description?: string | null;
};

type ModelConfig = {
  id: string;
  name: string;
  provider: string;
  base_url?: string | null;
  model_name?: string | null;
  api_key?: string | null;
  temperature: number;
  max_tokens: number;
  is_default: number;
};

type Skill = {
  id: string;
  name: string;
  display_name?: string | null;
  source: string;
  path?: string | null;
  enabled: number;
  risk_level: string;
};

type Memory = {
  id: string;
  type: string;
  title: string;
  content: string;
  tags?: string | null;
};

type UploadedFile = {
  id: string;
  original_name: string;
  relative_path: string;
  size?: number;
};

type Run = {
  id: string;
  project_id: string;
  task: string;
  status: string;
  started_at: string;
  finished_at?: string | null;
};

type RunEvent = {
  id: string;
  run_id: string;
  event_type: string;
  status: string;
  title: string;
  message?: string | null;
  payload?: string | null;
  created_at: string;
};

type Artifact = {
  id: string;
  name: string;
  artifact_type: string;
  relative_path: string;
  size?: number;
  created_at: string;
};

type LogLine = {
  id: string;
  stream: string;
  content: string;
  created_at: string;
};

type Tab = "timeline" | "artifacts" | "logs" | "memory" | "requests";

const tabs: Array<{ id: Tab; label: string }> = [
  { id: "timeline", label: "运行过程" },
  { id: "artifacts", label: "文件产物" },
  { id: "logs", label: "日志" },
  { id: "memory", label: "记忆" },
  { id: "requests", label: "模型请求" }
];

const defaultTools = [
  "GenericAgent 工具",
  "文件工具",
  "Python 工具",
  "Bash 工具",
  "浏览器工具"
];

async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const requestHeaders = (init?.headers || {}) as Record<string, string>;
  const headers = init?.body instanceof FormData ? init?.headers : { "Content-Type": "application/json", ...requestHeaders };
  const response = await fetch(`${API_BASE}${path}`, { ...init, headers });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || response.statusText);
  }
  return response.json() as Promise<T>;
}

function statusLabel(status: string) {
  const map: Record<string, string> = {
    queued: "排队",
    running: "运行中",
    completed: "完成",
    failed: "失败",
    success: "成功",
    waiting: "等待"
  };
  return map[status] || status;
}

function formatSize(size?: number) {
  if (!size && size !== 0) return "-";
  if (size < 1024) return `${size} B`;
  if (size < 1024 * 1024) return `${(size / 1024).toFixed(1)} KB`;
  return `${(size / 1024 / 1024).toFixed(1)} MB`;
}

export default function App() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState("");
  const [models, setModels] = useState<ModelConfig[]>([]);
  const [skills, setSkills] = useState<Skill[]>([]);
  const [memories, setMemories] = useState<Memory[]>([]);
  const [files, setFiles] = useState<UploadedFile[]>([]);
  const [runs, setRuns] = useState<Run[]>([]);
  const [currentRun, setCurrentRun] = useState<Run | null>(null);
  const [events, setEvents] = useState<RunEvent[]>([]);
  const [artifacts, setArtifacts] = useState<Artifact[]>([]);
  const [logs, setLogs] = useState<LogLine[]>([]);
  const [activeTab, setActiveTab] = useState<Tab>("timeline");
  const [task, setTask] = useState("请用 MockGenericAgentRunner 生成本项目的执行报告。");
  const [newProjectName, setNewProjectName] = useState("");
  const [selectedModelId, setSelectedModelId] = useState("");
  const [selectedSkillId, setSelectedSkillId] = useState("");
  const [isRunning, setIsRunning] = useState(false);
  const [notice, setNotice] = useState("");
  const [expandedSections, setExpandedSections] = useState<Record<string, boolean>>({
    projects: true,
    tools: true,
    skills: true,
    models: true,
    logs: false,
    memory: false,
    artifacts: false,
    files: true
  });
  const [modelDraft, setModelDraft] = useState({
    name: "DeepSeek",
    provider: "openai-compatible",
    base_url: "https://api.deepseek.com/v1",
    model_name: "deepseek-chat",
    api_key: "",
    temperature: 0.3,
    max_tokens: 8192,
    is_default: false
  });
  const [skillDraft, setSkillDraft] = useState({
    name: "ppt_writer",
    display_name: "PPT 生成技能",
    source: "local",
    path: "workspace/global_skills/ppt_writer",
    enabled: true,
    risk_level: "low"
  });
  const [memoryDraft, setMemoryDraft] = useState({
    title: "项目偏好",
    content: "",
    tags: "preference"
  });
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const streamRef = useRef<EventSource | null>(null);

  const selectedProject = projects.find((project) => project.id === selectedProjectId) || null;

  function toggleSection(section: string) {
    setExpandedSections((previous) => ({ ...previous, [section]: !previous[section] }));
  }

  function sectionSign(section: string) {
    return expandedSections[section] ? "-" : "+";
  }

  useEffect(() => {
    refreshProjects().catch((error) => setNotice(`连接后端失败：${error.message}`));
    return () => {
      streamRef.current?.close();
    };
  }, []);

  useEffect(() => {
    if (!selectedProjectId) return;
    refreshProjectData(selectedProjectId).catch((error) => setNotice(error.message));
  }, [selectedProjectId]);

  useEffect(() => {
    if (!selectedModelId && models.length) {
      const defaultModel = models.find((model) => model.is_default) || models[0];
      setSelectedModelId(defaultModel.id);
    }
  }, [models, selectedModelId]);

  useEffect(() => {
    if (!selectedSkillId && skills.length) {
      const enabledSkill = skills.find((skill) => skill.enabled) || skills[0];
      setSelectedSkillId(enabledSkill.id);
    }
  }, [skills, selectedSkillId]);

  async function refreshProjects() {
    const data = await api<Project[]>("/projects");
    setProjects(data);
    if (!selectedProjectId && data.length) {
      setSelectedProjectId(data[0].id);
    }
  }

  async function refreshProjectData(projectId: string) {
    const [modelData, skillData, memoryData, fileData, runData, artifactData] = await Promise.all([
      api<ModelConfig[]>(`/projects/${projectId}/models`),
      api<Skill[]>(`/projects/${projectId}/skills`),
      api<Memory[]>(`/projects/${projectId}/memories`),
      api<UploadedFile[]>(`/projects/${projectId}/files`),
      api<Run[]>(`/projects/${projectId}/runs`),
      api<Artifact[]>(`/projects/${projectId}/artifacts`)
    ]);
    setModels(modelData);
    setSkills(skillData);
    setMemories(memoryData);
    setFiles(fileData);
    setRuns(runData);
    setArtifacts(currentRun ? await api<Artifact[]>(`/runs/${currentRun.id}/artifacts`) : artifactData);
  }

  async function refreshRunDetails(runId: string) {
    const [runData, eventData, artifactData, logData] = await Promise.all([
      api<Run>(`/runs/${runId}`),
      api<RunEvent[]>(`/runs/${runId}/events`),
      api<Artifact[]>(`/runs/${runId}/artifacts`),
      api<LogLine[]>(`/runs/${runId}/logs`)
    ]);
    setCurrentRun(runData);
    setEvents(eventData);
    setArtifacts(artifactData);
    setLogs(logData);
  }

  async function createProject(event: FormEvent) {
    event.preventDefault();
    const name = newProjectName.trim();
    if (!name) return;
    const project = await api<Project>("/projects", {
      method: "POST",
      body: JSON.stringify({ name, description: "Mini Harness 项目" })
    });
    setNewProjectName("");
    await refreshProjects();
    setSelectedProjectId(project.id);
  }

  async function uploadFiles(event: ChangeEvent<HTMLInputElement>) {
    if (!selectedProjectId || !event.target.files?.length) return;
    const uploads = Array.from(event.target.files).map(async (file) => {
      const data = new FormData();
      data.append("file", file);
      return api<UploadedFile>(`/projects/${selectedProjectId}/files/upload`, {
        method: "POST",
        body: data
      });
    });
    await Promise.all(uploads);
    event.target.value = "";
    await refreshProjectData(selectedProjectId);
  }

  async function createModel(event: FormEvent) {
    event.preventDefault();
    if (!selectedProjectId) return;
    const created = await api<ModelConfig>(`/projects/${selectedProjectId}/models`, {
      method: "POST",
      body: JSON.stringify(modelDraft)
    });
    setSelectedModelId(created.id);
    await refreshProjectData(selectedProjectId);
  }

  async function createSkill(event: FormEvent) {
    event.preventDefault();
    if (!selectedProjectId) return;
    const created = await api<Skill>(`/projects/${selectedProjectId}/skills`, {
      method: "POST",
      body: JSON.stringify(skillDraft)
    });
    setSelectedSkillId(created.id);
    await refreshProjectData(selectedProjectId);
  }

  async function createMemory(event: FormEvent) {
    event.preventDefault();
    if (!selectedProjectId || !memoryDraft.content.trim()) return;
    await api<Memory>(`/projects/${selectedProjectId}/memories`, {
      method: "POST",
      body: JSON.stringify({ type: "project", ...memoryDraft })
    });
    setMemoryDraft({ ...memoryDraft, content: "" });
    await refreshProjectData(selectedProjectId);
  }

  async function startRun() {
    if (!selectedProjectId || !task.trim()) return;
    streamRef.current?.close();
    setIsRunning(true);
    setActiveTab("timeline");
    setEvents([]);
    setLogs([]);
    setArtifacts([]);
    const run = await api<Run>(`/projects/${selectedProjectId}/runs`, {
      method: "POST",
      body: JSON.stringify({
        task,
        model_config_id: selectedModelId || null,
        skill_id: selectedSkillId || null
      })
    });
    setCurrentRun(run);
    connectRunStream(run.id);
    await refreshProjectData(selectedProjectId);
  }

  function connectRunStream(runId: string) {
    const source = new EventSource(`${API_BASE}/runs/${runId}/stream`);
    streamRef.current = source;
    source.onmessage = (message) => {
      const event = JSON.parse(message.data) as RunEvent;
      setEvents((previous) => {
        if (previous.some((item) => item.id === event.id)) return previous;
        return [...previous, event];
      });
      refreshRunDetails(runId).catch(() => undefined);
    };
    source.addEventListener("done", () => {
      source.close();
      setIsRunning(false);
      refreshRunDetails(runId).catch(() => undefined);
      if (selectedProjectId) {
        refreshProjectData(selectedProjectId).catch(() => undefined);
      }
    });
    source.onerror = () => {
      source.close();
      setIsRunning(false);
    };
  }

  function stopListening() {
    streamRef.current?.close();
    setIsRunning(false);
  }

  async function selectRun(run: Run) {
    streamRef.current?.close();
    setCurrentRun(run);
    await refreshRunDetails(run.id);
    setActiveTab("timeline");
  }

  async function copyArtifactPath(artifactId: string) {
    const response = await api<{ relative_path: string }>(`/artifacts/${artifactId}/path`);
    await navigator.clipboard.writeText(response.relative_path);
    setNotice(`已复制相对路径：${response.relative_path}`);
  }

  function renderTimeline() {
    return (
      <div className="timeline">
        <div className="section-head">
          <div>
            <h2>{currentRun ? "当前任务" : "尚未运行任务"}</h2>
            <p>{currentRun?.task || "在下方输入任务后，MockGenericAgentRunner 会流式写入执行事件。"}</p>
          </div>
          {currentRun && <span className={`pill ${currentRun.status}`}>{statusLabel(currentRun.status)}</span>}
        </div>
        <div className="event-list">
          {events.length === 0 ? (
            <div className="empty">等待运行事件。</div>
          ) : (
            events.map((event, index) => (
              <div className="event-row" key={event.id}>
                <span className={`event-dot ${event.status}`}>{index + 1}</span>
                <div>
                  <strong>{event.title}</strong>
                  <p>{event.message}</p>
                </div>
                <span className={`mini-status ${event.status}`}>{statusLabel(event.status)}</span>
              </div>
            ))
          )}
        </div>
        <div className="run-history">
          <h3>历史运行</h3>
          <div className="compact-list">
            {runs.map((run) => (
              <button className="list-button" key={run.id} onClick={() => selectRun(run)}>
                <span>{run.task}</span>
                <em>{statusLabel(run.status)}</em>
              </button>
            ))}
          </div>
        </div>
      </div>
    );
  }

  function renderArtifacts() {
    return (
      <div>
        <div className="section-head">
          <div>
            <h2>文件产物</h2>
            <p>{currentRun ? `Run ${currentRun.id}` : "展示当前项目或当前运行生成的产物。"}</p>
          </div>
        </div>
        <div className="artifact-grid">
          {artifacts.length === 0 ? (
            <div className="empty">还没有产物。</div>
          ) : (
            artifacts.map((artifact) => (
              <div className="artifact-card" key={artifact.id}>
                <div>
                  <strong>{artifact.name}</strong>
                  <p>{artifact.relative_path}</p>
                </div>
                <div className="artifact-meta">
                  <span>{artifact.artifact_type}</span>
                  <span>{formatSize(artifact.size)}</span>
                </div>
                <div className="artifact-actions">
                  <button disabled title="桌面版可用">打开</button>
                  <a href={`${API_BASE}/artifacts/${artifact.id}/download`} target="_blank" rel="noreferrer">
                    下载
                  </a>
                  <button onClick={() => copyArtifactPath(artifact.id)}>复制路径</button>
                  <button disabled title="桌面版可用">打开所在文件夹</button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    );
  }

  function renderLogs() {
    return (
      <div>
        <div className="section-head">
          <div>
            <h2>GenericAgent mock 日志</h2>
            <p>v0.1 仅写入 MockGenericAgentRunner stdout/stderr。</p>
          </div>
        </div>
        <div className="log-console">
          {logs.length === 0 ? (
            <span>暂无日志。</span>
          ) : (
            logs.map((log) => (
              <div key={log.id}>
                <em>[{log.stream}]</em> {log.content}
              </div>
            ))
          )}
        </div>
      </div>
    );
  }

  function renderMemory() {
    return (
      <div className="split-panel">
        <form className="form-panel" onSubmit={createMemory}>
          <h2>新增项目记忆</h2>
          <input
            value={memoryDraft.title}
            onChange={(event) => setMemoryDraft({ ...memoryDraft, title: event.target.value })}
            placeholder="标题"
          />
          <textarea
            value={memoryDraft.content}
            onChange={(event) => setMemoryDraft({ ...memoryDraft, content: event.target.value })}
            placeholder="内容"
          />
          <input
            value={memoryDraft.tags}
            onChange={(event) => setMemoryDraft({ ...memoryDraft, tags: event.target.value })}
            placeholder="tags"
          />
          <button type="submit">新增记忆</button>
        </form>
        <div className="memory-list">
          {memories.map((memory) => (
            <article key={memory.id}>
              <strong>{memory.title}</strong>
              <p>{memory.content}</p>
              <span>{memory.tags}</span>
            </article>
          ))}
        </div>
      </div>
    );
  }

  function renderRequests() {
    return (
      <div className="settings-grid">
        <form className="form-panel" onSubmit={createModel}>
          <h2>大模型配置</h2>
          <input value={modelDraft.name} onChange={(event) => setModelDraft({ ...modelDraft, name: event.target.value })} />
          <input
            value={modelDraft.provider}
            onChange={(event) => setModelDraft({ ...modelDraft, provider: event.target.value })}
          />
          <input
            value={modelDraft.base_url}
            onChange={(event) => setModelDraft({ ...modelDraft, base_url: event.target.value })}
          />
          <input
            value={modelDraft.model_name}
            onChange={(event) => setModelDraft({ ...modelDraft, model_name: event.target.value })}
          />
          <input
            value={modelDraft.api_key}
            type="password"
            onChange={(event) => setModelDraft({ ...modelDraft, api_key: event.target.value })}
            placeholder="API Key"
          />
          <button type="submit">新增模型</button>
          <div className="compact-list">
            {models.map((model) => (
              <button className="list-button" key={model.id} type="button" onClick={() => setSelectedModelId(model.id)}>
                <span>{model.name}</span>
                <em>{model.api_key || "无 key"}</em>
              </button>
            ))}
          </div>
        </form>
        <form className="form-panel" onSubmit={createSkill}>
          <h2>技能配置</h2>
          <input value={skillDraft.name} onChange={(event) => setSkillDraft({ ...skillDraft, name: event.target.value })} />
          <input
            value={skillDraft.display_name}
            onChange={(event) => setSkillDraft({ ...skillDraft, display_name: event.target.value })}
          />
          <select
            value={skillDraft.source}
            onChange={(event) => setSkillDraft({ ...skillDraft, source: event.target.value })}
          >
            <option value="local">local</option>
            <option value="generic_agent">generic_agent</option>
            <option value="clawhub_imported">clawhub_imported</option>
          </select>
          <input value={skillDraft.path} onChange={(event) => setSkillDraft({ ...skillDraft, path: event.target.value })} />
          <button type="submit">新增技能</button>
          <div className="compact-list">
            {skills.map((skill) => (
              <button className="list-button" key={skill.id} type="button" onClick={() => setSelectedSkillId(skill.id)}>
                <span>{skill.display_name || skill.name}</span>
                <em>{skill.source}</em>
              </button>
            ))}
          </div>
        </form>
      </div>
    );
  }

  function renderActiveTab() {
    if (activeTab === "timeline") return renderTimeline();
    if (activeTab === "artifacts") return renderArtifacts();
    if (activeTab === "logs") return renderLogs();
    if (activeTab === "memory") return renderMemory();
    return renderRequests();
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <span>MH</span>
          <div>
            <strong>Mini Harness</strong>
            <small>GenericAgent Web Shell</small>
          </div>
        </div>
        <form className="new-project" onSubmit={createProject}>
          <input
            value={newProjectName}
            onChange={(event) => setNewProjectName(event.target.value)}
            placeholder="新建项目"
          />
          <button type="submit">新增</button>
        </form>
        <div className="sidebar-section">
          <button className="section-toggle" onClick={() => toggleSection("projects")}>
            <span>{sectionSign("projects")}</span>
            <strong>项目</strong>
          </button>
          {expandedSections.projects && (
            <div className="section-content">
              {projects.map((project) => (
                <button
                  className={`project-item ${project.id === selectedProjectId ? "active" : ""}`}
                  key={project.id}
                  onClick={() => {
                    setSelectedProjectId(project.id);
                    setCurrentRun(null);
                    setEvents([]);
                    setLogs([]);
                  }}
                >
                  <span>{project.name}</span>
                  <small>{project.description}</small>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="sidebar-section resources">
          <h3>当前项目</h3>
          <button className="section-toggle" onClick={() => toggleSection("tools")}>
            <span>{sectionSign("tools")}</span>
            <strong>工具 Tools</strong>
          </button>
          {expandedSections.tools && (
            <div className="section-content nested-list">
              {defaultTools.map((tool) => (
                <button className="resource-row" key={tool} type="button">
                  <span>{tool}</span>
                </button>
              ))}
            </div>
          )}

          <button className="section-toggle" onClick={() => toggleSection("skills")}>
            <span>{sectionSign("skills")}</span>
            <strong>技能 Skills</strong>
          </button>
          {expandedSections.skills && (
            <div className="section-content nested-list">
              {skills.length === 0 ? (
                <p>暂无技能</p>
              ) : (
                skills.map((skill) => (
                  <button
                    className={`resource-row ${skill.id === selectedSkillId ? "active" : ""}`}
                    key={skill.id}
                    type="button"
                    onClick={() => setSelectedSkillId(skill.id)}
                  >
                    <span>{skill.display_name || skill.name}</span>
                  </button>
                ))
              )}
            </div>
          )}

          <button className="section-toggle" onClick={() => toggleSection("models")}>
            <span>{sectionSign("models")}</span>
            <strong>大模型配置 Models</strong>
          </button>
          {expandedSections.models && (
            <div className="section-content nested-list">
              {models.length === 0 ? (
                <p>暂无模型</p>
              ) : (
                models.map((model) => (
                  <button
                    className={`resource-row ${model.id === selectedModelId ? "active" : ""}`}
                    key={model.id}
                    type="button"
                    onClick={() => setSelectedModelId(model.id)}
                  >
                    <span>{model.name}</span>
                  </button>
                ))
              )}
            </div>
          )}

          <button className="section-toggle" onClick={() => toggleSection("logs")}>
            <span>{sectionSign("logs")}</span>
            <strong>日志 Logs</strong>
          </button>
          {expandedSections.logs && (
            <div className="section-content nested-list">
              {["运行日志", "GenericAgent 输出", "工具调用", "错误日志"].map((item) => (
                <button className="resource-row" key={item} type="button" onClick={() => setActiveTab("logs")}>
                  <span>{item}</span>
                </button>
              ))}
            </div>
          )}

          <button className="section-toggle" onClick={() => toggleSection("memory")}>
            <span>{sectionSign("memory")}</span>
            <strong>记忆 Memory</strong>
          </button>
          {expandedSections.memory && (
            <div className="section-content nested-list">
              {memories.length === 0 ? (
                <p>暂无记忆</p>
              ) : (
                memories.map((memory) => (
                  <button className="resource-row" key={memory.id} type="button" onClick={() => setActiveTab("memory")}>
                    <span>{memory.title}</span>
                  </button>
                ))
              )}
            </div>
          )}

          <button className="section-toggle" onClick={() => toggleSection("artifacts")}>
            <span>{sectionSign("artifacts")}</span>
            <strong>产物 Artifacts</strong>
          </button>
          {expandedSections.artifacts && (
            <div className="section-content nested-list">
              {artifacts.length === 0 ? (
                <p>暂无产物</p>
              ) : (
                artifacts.map((artifact) => (
                  <button className="resource-row" key={artifact.id} type="button" onClick={() => setActiveTab("artifacts")}>
                    <span>{artifact.name}</span>
                  </button>
                ))
              )}
            </div>
          )}
        </div>

        <div className="sidebar-section file-list">
          <button className="section-toggle" onClick={() => toggleSection("files")}>
            <span>{sectionSign("files")}</span>
            <strong>上传文件</strong>
          </button>
          {expandedSections.files && (
            <div className="section-content">
              {files.length === 0 ? <p>暂无文件</p> : files.map((file) => <p key={file.id}>{file.original_name}</p>)}
            </div>
          )}
        </div>
      </aside>

      <main className="workspace">
        <header className="topbar">
          <div>
            <strong>{selectedProject?.name || "未选择项目"}</strong>
            <span>{selectedModelId ? models.find((item) => item.id === selectedModelId)?.name : "未选择模型"}</span>
            <span>{isRunning ? "运行中" : "就绪"}</span>
          </div>
          {notice && <button className="notice" onClick={() => setNotice("")}>{notice}</button>}
        </header>

        <section className="upper-panel">
          <nav className="tabs">
            {tabs.map((tab) => (
              <button className={activeTab === tab.id ? "active" : ""} key={tab.id} onClick={() => setActiveTab(tab.id)}>
                {tab.label}
              </button>
            ))}
          </nav>
          <div className="tab-content">{renderActiveTab()}</div>
        </section>

        <section className="composer">
          <div className="composer-top">
            <span>当前项目：{selectedProject?.name || "-"}</span>
            <span>附件：{files.length} 个</span>
          </div>
          <textarea value={task} onChange={(event) => setTask(event.target.value)} />
          <div className="composer-actions">
            <input ref={fileInputRef} type="file" multiple onChange={uploadFiles} hidden />
            <button type="button" onClick={() => fileInputRef.current?.click()}>
              上传文件
            </button>
            <select value={selectedModelId} onChange={(event) => setSelectedModelId(event.target.value)}>
              {models.map((model) => (
                <option key={model.id} value={model.id}>
                  {model.name}
                </option>
              ))}
            </select>
            <select value={selectedSkillId} onChange={(event) => setSelectedSkillId(event.target.value)}>
              {skills.map((skill) => (
                <option key={skill.id} value={skill.id}>
                  {skill.display_name || skill.name}
                </option>
              ))}
            </select>
            <label className="toggle">
              <input type="checkbox" disabled />
              高风险工具
            </label>
            <button className="primary" type="button" onClick={startRun} disabled={isRunning || !selectedProjectId}>
              运行
            </button>
            <button type="button" onClick={stopListening} disabled={!isRunning}>
              停止
            </button>
          </div>
        </section>
      </main>
    </div>
  );
}
