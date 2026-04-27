# Mini Harness：基于 GenericAgent 开源内核的 Codex 可执行开发方案

> 目标：开发一个“迷你 OpenClaw / Codex 式 Agent 工作台”，但**不从零重写 GenericAgent**。  
> 核心思路：**GenericAgent 作为开源执行内核引入，Mini Harness 只做项目化外壳、Web 工作台、配置管理、日志展示、记忆与产物管理。**  
> 推荐路线：先做 Web Core，再封装 Win / Mac 桌面版。  
> 当前文件用途：可直接交给 Codex 在空仓库中执行开发。

---

## 0. 最重要的设计原则

本项目不要重新开发 GenericAgent。

正确分工是：

```text
GenericAgent = 执行内核 / Agent Loop / 工具调用 / 自进化技能与记忆机制
Mini Harness = 项目化管理台 / Web UI / 模型配置 / 技能管理 / 日志 / 记忆 / 产物管理
```

也就是：

```text
不是：
Mini Harness 自己重写一套 GenericAgent

而是：
Mini Harness 引入 https://github.com/lsdefine/GenericAgent
并在外面包一层可视化、项目化、可配置的工作台
```

---

## 1. 产品定位

Mini Harness 是一个轻量级本地 Agent Harness 工作台。

它的目标不是完整复刻 OpenClaw，而是围绕以下能力做一个最小可用系统：

```text
1. 左侧类似 OpenCode / Trae 的项目菜单
2. 右侧上方展示模型运行内容、工具调用过程、日志和文件产物
3. 右侧下方是对话输入框
4. 支持上传文件
5. 支持选择模型
6. 支持选择技能
7. 支持新建不同项目
8. 支持项目内工具、技能、模型、日志、记忆、产物管理
9. 后续直接调用 GenericAgent 开源代码执行任务
10. 后续可打包成 Win / Mac 桌面客户端
```

一句话定义：

> Mini Harness 是 GenericAgent 的项目化 Web / 桌面外壳，让用户可以通过类似 Codex 的工作台界面调用 GenericAgent 完成任务，并集中管理模型、技能、文件、日志、记忆和产物。

---

## 2. 总体架构

```text
Mini Harness
│
├── Frontend Web 工作台
│   ├── 左侧项目资源区
│   ├── 右侧上方运行展示区
│   ├── 右侧下方任务输入区
│   ├── 文件上传
│   ├── 模型选择
│   ├── 技能选择
│   └── 文件产物展示
│
├── Backend 本地服务
│   ├── 项目管理
│   ├── 文件上传与 workspace 管理
│   ├── 模型配置管理
│   ├── 技能管理
│   ├── GenericAgent 调用器
│   ├── 日志流式输出
│   ├── 记忆展示
│   └── 产物登记与下载
│
├── Vendor Runtime
│   └── GenericAgent 开源代码
│       ├── agent_loop.py
│       ├── agentmain.py
│       ├── llmcore.py
│       ├── assets/tools_schema.json
│       ├── memory/
│       ├── plugins/
│       └── frontends/
│
└── Workspace 本地项目目录
    ├── projects/
    ├── global_skills/
    ├── logs/
    └── artifacts/
```

---

## 3. 推荐技术栈

### 前端

```text
React + Vite + TypeScript
```

UI 风格：

```text
Codex / Trae / OpenCode 风格
左侧项目资源区
右侧上方运行展示区
右侧下方任务输入区
```

### 后端

```text
FastAPI + SQLite + 本地文件系统
```

原因：

```text
1. GenericAgent 是 Python 项目，FastAPI 更容易调用
2. 后续 PPT、文件处理、脚本调用都适合 Python
3. 本地优先，SQLite 足够支撑 MVP
```

### GenericAgent 引入方式

第一阶段不强制下载，先做 mock runner。  
第二阶段通过 `vendor/GenericAgent` 引入开源代码：

```bash
git clone https://github.com/lsdefine/GenericAgent.git vendor/GenericAgent
```

或者后续使用 git submodule：

```bash
git submodule add https://github.com/lsdefine/GenericAgent.git vendor/GenericAgent
```

### 桌面版

第一阶段不做桌面打包。

后续可选：

```text
Tauri：适合轻量正式版
Electron：适合快速内部演示版
```

---

## 4. 仓库目录结构

Codex 应按下面目录创建项目。

```text
mini-harness/
├── apps/
│   └── web/
│       ├── src/
│       ├── package.json
│       ├── vite.config.ts
│       └── README.md
│
├── server/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   │   ├── projects.py
│   │   │   ├── files.py
│   │   │   ├── models.py
│   │   │   ├── skills.py
│   │   │   ├── memories.py
│   │   │   ├── runs.py
│   │   │   └── artifacts.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── paths.py
│   │   │   └── security.py
│   │   ├── db/
│   │   │   ├── database.py
│   │   │   └── schema.sql
│   │   ├── schemas/
│   │   │   └── dto.py
│   │   └── services/
│   │       ├── project_service.py
│   │       ├── file_service.py
│   │       ├── model_config_service.py
│   │       ├── skill_service.py
│   │       ├── memory_service.py
│   │       ├── artifact_service.py
│   │       ├── log_stream_service.py
│   │       └── generic_agent_runner.py
│   │
│   ├── requirements.txt
│   └── README.md
│
├── vendor/
│   └── GenericAgent/
│       └── .gitkeep
│
├── workspace/
│   ├── projects/
│   ├── global_skills/
│   ├── logs/
│   └── artifacts/
│
├── docs/
│   ├── architecture.md
│   ├── api.md
│   ├── generic-agent-integration.md
│   ├── desktop-packaging.md
│   └── roadmap.md
│
├── AGENTS.md
├── README.md
└── MINI_HARNESS_GENERICAGENT_CODEX_PLAN.md
```

---

## 5. 核心页面设计

### 5.1 页面布局

```text
┌──────────────────────────────────────────────────────────────┐
│ 顶部栏：Mini Harness｜当前项目｜当前模型｜运行状态｜设置          │
├────────────────┬─────────────────────────────────────────────┤
│ 左侧项目资源区   │ 右侧上方：运行展示区                          │
│                │                                             │
│ 项目列表         │ [运行过程] [文件产物] [日志] [记忆] [模型请求]   │
│ + 新建项目       │                                             │
│                │ 当前任务：生成 Mini Harness 介绍 PPT             │
│ 当前项目         │ ✓ 接收用户输入                                │
│ ├ 工具 Tools    │ ✓ 准备项目 workspace                           │
│ ├ 技能 Skills   │ ✓ 调用 GenericAgent Runner                     │
│ ├ 模型 Models   │ → 正在执行任务                                 │
│ ├ 日志 Logs     │                                             │
│ ├ 记忆 Memory   │                                             │
│ └ 产物 Artifacts│                                             │
│                ├─────────────────────────────────────────────┤
│                │ 右侧下方：任务输入区                           │
│                │                                             │
│                │ 附件：需求.docx、资料.pdf、模板.pptx             │
│                │ 输入框：帮我基于这些资料生成一个 12 页 PPT        │
│                │ [+上传] [模型: DeepSeek ▼] [技能: PPT生成 ▼] [运行] │
└────────────────┴─────────────────────────────────────────────┘
```

### 5.2 左侧项目资源区

左侧必须包括：

```text
项目
├── 默认项目
├── OpenClaw 介绍 PPT
├── 标书生成
└── + 新建项目

当前项目
├── 工具 Tools
│   ├── GenericAgent 工具
│   ├── 文件工具
│   ├── Python 工具
│   ├── Bash 工具
│   └── 浏览器工具
│
├── 技能 Skills
│   ├── 本地技能
│   ├── GenericAgent Skills
│   ├── ClawHub 待引入技能
│   └── 新建技能
│
├── 大模型配置 Models
│   ├── DeepSeek
│   ├── 通义千问
│   ├── OpenAI Compatible
│   └── 本地模型
│
├── 日志 Logs
│   ├── 运行日志
│   ├── GenericAgent 输出
│   ├── 工具调用
│   └── 错误日志
│
├── 记忆 Memory
│   ├── 项目记忆
│   ├── GenericAgent Memory
│   ├── 用户偏好
│   └── 任务归档
│
└── 产物 Artifacts
    ├── PPTX
    ├── PDF
    ├── HTML
    ├── Markdown
    └── 图片
```

### 5.3 右侧上方展示区

必须有 5 个 Tab：

```text
1. 运行过程
2. 文件产物
3. 日志
4. 记忆
5. 模型请求
```

运行过程示例：

```text
任务：帮我生成一个介绍 Mini Harness 的 12 页 PPT

执行链路：
1. 接收任务                         成功
2. 创建项目运行目录                   成功
3. 写入上传文件                       成功，3 个文件
4. 生成 GenericAgent 输入上下文         成功
5. 调用 GenericAgent Runner            运行中
6. 监听 GenericAgent 输出日志           运行中
7. 收集生成文件                       等待中
8. 登记产物到项目空间                  等待中
```

### 5.4 右侧下方输入区

输入区必须包括：

```text
1. 多行任务输入框
2. 上传文件按钮
3. 模型选择下拉框
4. 技能选择下拉框
5. 运行按钮
6. 停止按钮
7. 当前项目提示
8. 可选：工具权限开关
```

---

## 6. 数据模型

使用 SQLite。

### 6.1 projects

```sql
CREATE TABLE IF NOT EXISTS projects (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  description TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
```

### 6.2 model_configs

```sql
CREATE TABLE IF NOT EXISTS model_configs (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  name TEXT NOT NULL,
  provider TEXT NOT NULL,
  base_url TEXT,
  model_name TEXT,
  api_key TEXT,
  temperature REAL DEFAULT 0.3,
  max_tokens INTEGER DEFAULT 8192,
  is_default INTEGER DEFAULT 0,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
```

注意：返回前端时 `api_key` 必须脱敏。

### 6.3 skills

```sql
CREATE TABLE IF NOT EXISTS skills (
  id TEXT PRIMARY KEY,
  project_id TEXT,
  name TEXT NOT NULL,
  display_name TEXT,
  source TEXT NOT NULL,
  path TEXT,
  enabled INTEGER DEFAULT 1,
  risk_level TEXT DEFAULT 'low',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
```

`source` 可取值：

```text
local
generic_agent
clawhub_imported
```

### 6.4 memories

```sql
CREATE TABLE IF NOT EXISTS memories (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  type TEXT NOT NULL,
  title TEXT NOT NULL,
  content TEXT NOT NULL,
  tags TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
```

### 6.5 files

```sql
CREATE TABLE IF NOT EXISTS files (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  original_name TEXT NOT NULL,
  stored_name TEXT NOT NULL,
  relative_path TEXT NOT NULL,
  size INTEGER,
  mime_type TEXT,
  created_at TEXT NOT NULL
);
```

### 6.6 runs

```sql
CREATE TABLE IF NOT EXISTS runs (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  task TEXT NOT NULL,
  model_config_id TEXT,
  skill_id TEXT,
  status TEXT NOT NULL,
  started_at TEXT NOT NULL,
  finished_at TEXT
);
```

### 6.7 run_events

```sql
CREATE TABLE IF NOT EXISTS run_events (
  id TEXT PRIMARY KEY,
  run_id TEXT NOT NULL,
  event_type TEXT NOT NULL,
  status TEXT NOT NULL,
  title TEXT NOT NULL,
  message TEXT,
  payload TEXT,
  created_at TEXT NOT NULL
);
```

### 6.8 artifacts

```sql
CREATE TABLE IF NOT EXISTS artifacts (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  run_id TEXT,
  name TEXT NOT NULL,
  artifact_type TEXT NOT NULL,
  relative_path TEXT NOT NULL,
  size INTEGER,
  created_at TEXT NOT NULL
);
```

### 6.9 generic_agent_logs

```sql
CREATE TABLE IF NOT EXISTS generic_agent_logs (
  id TEXT PRIMARY KEY,
  run_id TEXT NOT NULL,
  stream TEXT NOT NULL,
  content TEXT NOT NULL,
  created_at TEXT NOT NULL
);
```

---

## 7. 后端 API

### 7.1 基础

```text
GET /api/health
```

### 7.2 项目

```text
GET    /api/projects
POST   /api/projects
GET    /api/projects/{project_id}
DELETE /api/projects/{project_id}
```

### 7.3 文件

```text
POST /api/projects/{project_id}/files/upload
GET  /api/projects/{project_id}/files
```

### 7.4 模型配置

```text
GET  /api/projects/{project_id}/models
POST /api/projects/{project_id}/models
PUT  /api/projects/{project_id}/models/{model_id}
```

### 7.5 技能

```text
GET  /api/projects/{project_id}/skills
POST /api/projects/{project_id}/skills
PUT  /api/projects/{project_id}/skills/{skill_id}
```

### 7.6 记忆

```text
GET  /api/projects/{project_id}/memories
POST /api/projects/{project_id}/memories
```

### 7.7 运行任务

```text
POST /api/projects/{project_id}/runs
GET  /api/projects/{project_id}/runs
GET  /api/runs/{run_id}
GET  /api/runs/{run_id}/events
GET  /api/runs/{run_id}/stream
```

`/api/runs/{run_id}/stream` 使用 SSE。

### 7.8 产物

```text
GET /api/runs/{run_id}/artifacts
GET /api/projects/{project_id}/artifacts
GET /api/artifacts/{artifact_id}/download
GET /api/artifacts/{artifact_id}/path
```

Web 版中 `path` 只返回相对路径，不返回敏感绝对路径。

---

## 8. GenericAgent 引入方案

### 8.1 v0.1：先做 MockGenericAgentRunner

第一阶段不要求真实运行 GenericAgent。

需要实现：

```text
GenericAgentRunner 接口
MockGenericAgentRunner 实现
```

`MockGenericAgentRunner` 模拟以下过程：

```text
1. 接收任务
2. 准备项目 workspace
3. 读取上传文件列表
4. 读取模型配置
5. 读取技能配置
6. 模拟 GenericAgent 执行
7. 写入日志
8. 生成 mock 文件产物
9. 完成任务
```

生成产物：

```text
execution_report.md
generic_agent_input.md
mock_result.txt
```

### 8.2 v0.2：引入 GenericAgent 开源代码

通过以下方式引入：

```bash
git clone https://github.com/lsdefine/GenericAgent.git vendor/GenericAgent
```

Mini Harness 不修改 GenericAgent 核心代码，优先做外部调用。

推荐调用方式：

```text
方式一：subprocess 调用 GenericAgent 入口脚本
方式二：封装 GenericAgent Python 模块调用
```

第一版建议使用 subprocess，因为最简单、耦合最低。

### 8.3 GenericAgentRunner 设计

```python
class GenericAgentRunner:
    def run(
        self,
        project_id: str,
        run_id: str,
        task: str,
        workspace_path: str,
        model_config: dict | None,
        skill_config: dict | None,
        uploaded_files: list[dict],
    ) -> None:
        ...
```

### 8.4 SubprocessGenericAgentRunner

后续实现：

```python
class SubprocessGenericAgentRunner(GenericAgentRunner):
    def run(...):
        # 1. 准备 GenericAgent 输入文件
        # 2. 准备 GenericAgent mykey.py 或环境变量
        # 3. 调用 vendor/GenericAgent/agentmain.py
        # 4. 捕获 stdout/stderr
        # 5. 写入 generic_agent_logs
        # 6. 写入 run_events
        # 7. 扫描 output/artifacts
        # 8. 登记 artifacts
```

### 8.5 输入上下文文件

每次运行前，在项目 workspace 生成：

```text
workspace/projects/{project_id}/runs/{run_id}/generic_agent_input.md
```

内容包括：

```markdown
# GenericAgent Task Input

## User Task

用户输入的任务。

## Project Context

项目名称、项目描述。

## Uploaded Files

上传文件列表和路径。

## Selected Model

模型名称、provider、base_url、model_name。

## Selected Skill

技能名称、技能路径、技能说明。

## Constraints

- 只允许在当前项目 workspace 中读写文件。
- 生成结果写入 output 或 artifacts 目录。
- 不要访问用户 home、.ssh、.env、浏览器 cookie。
```

### 8.6 模型配置与 GenericAgent 的关系

Mini Harness 页面维护模型配置。

后续接入 GenericAgent 时，由 `model_config_service.py` 生成 GenericAgent 可识别的配置文件或环境变量。

第一阶段只生成一个说明文件：

```text
workspace/projects/{project_id}/runs/{run_id}/model_config_for_generic_agent.json
```

后续再适配 GenericAgent 的 `mykey.py` 或配置机制。

### 8.7 技能与 GenericAgent 的关系

Mini Harness 不自己发明复杂技能系统。

技能来源分三类：

```text
local：Mini Harness 本地技能
generic_agent：GenericAgent 原生技能 / memory / SOP
clawhub_imported：后续从 ClawHub 或 OpenClaw skills 导入的技能
```

v0.1 只做技能元数据管理。  
v0.2 后把技能路径挂载到 GenericAgent 可读取的目录中。

---

## 9. 安全要求

即使引入 GenericAgent，也要明确安全边界。

### 9.1 workspace 限制

所有项目文件必须在：

```text
workspace/projects/{project_id}/
```

### 9.2 禁止路径穿越

所有后端文件操作都必须校验：

```text
禁止 ../
禁止访问 workspace 外部路径
禁止读取绝对敏感路径
```

### 9.3 GenericAgent 安全边界

第一阶段不开放真实 GenericAgent。  
第二阶段接入时，必须提醒：

```text
GenericAgent 具备本地执行工具能力。
Mini Harness 需要在外层限制 workspace、日志、文件产物和工具权限。
高风险工具必须显式启用。
```

### 9.4 API Key

```text
1. API Key 不得写入日志
2. 返回前端必须脱敏
3. README 中说明生产环境应使用系统密钥管理
4. v0.1 可以存在 SQLite 中，但必须标注仅适合本地开发
```

---

## 10. AGENTS.md

请 Codex 在仓库根目录创建以下 `AGENTS.md`。

```markdown
# AGENTS.md

## Project

Mini Harness

## Core principle

Do not reimplement GenericAgent.

This project is a lightweight Web/Core shell around the open-source GenericAgent project:

https://github.com/lsdefine/GenericAgent

GenericAgent should be introduced under `vendor/GenericAgent` in a later phase.

Mini Harness is responsible for:

- Web workbench UI
- Project management
- Workspace management
- File upload
- Model configuration management
- Skill metadata management
- Memory display and project memory
- Run event streaming
- GenericAgent stdout/stderr/log display
- Artifact collection and download

Mini Harness is not responsible for reimplementing:

- GenericAgent agent loop
- GenericAgent LLM core
- GenericAgent full tool system
- GenericAgent self-evolving memory logic

## Architecture

- Frontend: React + Vite + TypeScript
- Backend: FastAPI + SQLite
- Storage: local filesystem under `workspace/`
- Runtime: `GenericAgentRunner` abstraction
- v0.1 runner: `MockGenericAgentRunner`
- v0.2 runner: `SubprocessGenericAgentRunner` calling `vendor/GenericAgent`

## UI layout

The UI should look like a lightweight Codex / Trae / OpenCode style workbench:

- Left sidebar: projects and project resources.
- Main upper panel: run timeline, artifacts, logs, memory, model requests.
- Bottom composer: task input, upload files, model selector, skill selector, run and stop buttons.

## v0.1 scope

Implement:

- Project CRUD
- File upload
- Model config CRUD
- Skill metadata CRUD
- Memory CRUD
- Run creation
- SSE run stream
- Mock GenericAgent run
- Mock artifacts
- Artifact download
- Logs display
- README and docs

Do not implement in v0.1:

- Real GenericAgent execution
- Real ClawHub installation
- Real shell execution
- Desktop packaging
- Multi-user authentication

## Safety

- All project files must be under `workspace/projects/{project_id}/`.
- Prevent path traversal.
- Never expose API keys in logs.
- Mask API keys in API responses.
- Do not run user shell commands in v0.1.
- When GenericAgent is integrated later, use subprocess isolation and workspace controls.

## Done means

The project is done for v0.1 when:

- Backend starts.
- Frontend starts.
- User can create and select a project.
- User can upload files.
- User can configure model metadata.
- User can configure skill metadata.
- User can add memory.
- User can submit a task.
- MockGenericAgentRunner streams events to the upper run panel.
- Mock artifacts are generated and shown.
- User can download artifacts.
- README explains how to run backend and frontend.
- docs explain how GenericAgent will be introduced under vendor/GenericAgent.
```

---

## 11. Codex 首轮运行提示词

把下面这段直接复制给 Codex。

```text
请根据仓库根目录的 MINI_HARNESS_GENERICAGENT_CODEX_PLAN.md 和 AGENTS.md，从空仓库开始实现 Mini Harness v0.1。

非常重要：
本项目不要重新开发 GenericAgent。
GenericAgent 后续作为开源代码引入到 vendor/GenericAgent。
Mini Harness 只做 GenericAgent 的项目化 Web 外壳和管理台。

v0.1 不需要真实运行 GenericAgent，请先实现 MockGenericAgentRunner。
但代码结构必须预留 SubprocessGenericAgentRunner，后续用于调用 vendor/GenericAgent。

请完成以下内容：

1. 仓库结构
- 创建 apps/web 作为前端。
- 创建 server 作为 FastAPI 后端。
- 创建 vendor/GenericAgent/.gitkeep，表示后续放 GenericAgent 开源代码。
- 创建 workspace/projects、workspace/global_skills、workspace/logs、workspace/artifacts。
- 创建 docs/architecture.md、docs/api.md、docs/generic-agent-integration.md、docs/desktop-packaging.md、docs/roadmap.md。
- 创建 README.md。

2. 前端
使用 React + Vite + TypeScript。

页面形态：
- 左侧项目资源区。
- 右侧上方运行展示区。
- 右侧下方任务输入区。

左侧项目资源区包括：
- 项目列表。
- 新建项目按钮。
- 当前项目下的折叠菜单：
  - 工具 Tools
  - 技能 Skills
  - 大模型配置 Models
  - 日志 Logs
  - 记忆 Memory
  - 产物 Artifacts

右侧上方展示区包括 Tab：
- 运行过程
- 文件产物
- 日志
- 记忆
- 模型请求

右侧下方任务输入区包括：
- 多行任务输入框。
- 上传文件按钮。
- 模型选择下拉框。
- 技能选择下拉框。
- 运行按钮。
- 停止按钮。
- 当前项目提示。

前端必须支持：
- 创建项目。
- 切换项目。
- 上传文件。
- 新增模型配置。
- 新增技能配置。
- 新增项目记忆。
- 输入任务并运行。
- 通过 SSE 展示 mock GenericAgent 执行事件。
- 在产物 Tab 展示 mock 产物文件。
- 下载产物文件。
- 展示日志。

3. 后端
使用 FastAPI + SQLite。

实现 API：
- GET /api/health
- GET /api/projects
- POST /api/projects
- GET /api/projects/{project_id}
- DELETE /api/projects/{project_id}
- POST /api/projects/{project_id}/files/upload
- GET /api/projects/{project_id}/files
- GET /api/projects/{project_id}/models
- POST /api/projects/{project_id}/models
- PUT /api/projects/{project_id}/models/{model_id}
- GET /api/projects/{project_id}/skills
- POST /api/projects/{project_id}/skills
- PUT /api/projects/{project_id}/skills/{skill_id}
- GET /api/projects/{project_id}/memories
- POST /api/projects/{project_id}/memories
- POST /api/projects/{project_id}/runs
- GET /api/projects/{project_id}/runs
- GET /api/runs/{run_id}
- GET /api/runs/{run_id}/events
- GET /api/runs/{run_id}/stream
- GET /api/runs/{run_id}/artifacts
- GET /api/projects/{project_id}/artifacts
- GET /api/artifacts/{artifact_id}/download
- GET /api/artifacts/{artifact_id}/path

4. 数据库
使用 SQLite，至少创建：
- projects
- model_configs
- skills
- memories
- files
- runs
- run_events
- artifacts
- generic_agent_logs

5. GenericAgent Runner
实现：
- GenericAgentRunner 抽象
- MockGenericAgentRunner
- SubprocessGenericAgentRunner 占位类

v0.1 使用 MockGenericAgentRunner。

MockGenericAgentRunner 执行过程：
- 接收任务
- 准备项目 workspace
- 读取上传文件列表
- 读取模型配置
- 读取技能配置
- 生成 generic_agent_input.md
- 模拟调用 GenericAgent
- 写入 generic_agent_logs
- 写入 run_events
- 生成 execution_report.md
- 生成 mock_result.txt
- 登记 artifacts
- 标记 run 完成

6. 安全
- 所有上传文件保存到 workspace/projects/{project_id}/input/
- 所有运行文件保存到 workspace/projects/{project_id}/runs/{run_id}/
- 所有产物保存到 workspace/projects/{project_id}/artifacts/{run_id}/
- 禁止路径穿越
- API Key 返回前端时脱敏
- 日志不得出现 API Key
- v0.1 不执行真实 shell 命令
- v0.1 不真实调用 GenericAgent

7. 文档
README.md 必须写清楚：
- 项目定位
- 不重写 GenericAgent
- v0.1 使用 MockGenericAgentRunner
- 后续将 GenericAgent 放入 vendor/GenericAgent
- 后端启动命令
- 前端启动命令

docs/generic-agent-integration.md 必须说明：
- 如何 clone GenericAgent 到 vendor/GenericAgent
- 后续如何用 SubprocessGenericAgentRunner 调用它
- 如何把项目 workspace、上传文件、模型配置、技能配置传给 GenericAgent
- 如何收集 stdout/stderr/logs/artifacts

8. 验收
完成后请尽量运行：
- 后端基础检查
- 前端 npm run build

如果环境不支持运行，请说明原因。

最后请总结：
- 已创建哪些文件
- 如何启动
- v0.1 已完成什么
- 下一步如何引入真实 GenericAgent
```

---

## 12. 第二轮 Codex 提示词：真实引入 GenericAgent

v0.1 完成后，再执行下面提示词。

```text
请在当前 Mini Harness v0.1 基础上，正式引入 GenericAgent 开源代码。

要求：

1. 在 vendor/GenericAgent 下引入：
https://github.com/lsdefine/GenericAgent

如果当前环境不能联网，请保留文档和脚本：
- scripts/install_generic_agent.sh
- scripts/install_generic_agent.ps1

2. 实现 SubprocessGenericAgentRunner：
- 不修改 GenericAgent 核心代码。
- 通过 subprocess 调用 GenericAgent 的入口。
- 捕获 stdout/stderr。
- 将 stdout/stderr 写入 generic_agent_logs。
- 将关键输出转成 run_events。
- 运行结束后扫描项目 artifacts 目录并登记产物。

3. 输入准备：
每次运行前生成：
- generic_agent_input.md
- uploaded_files.json
- selected_model.json
- selected_skill.json

4. 模型配置：
先不要强行适配所有 GenericAgent 配置机制。
先生成 model_config_for_generic_agent.json。
同时在 docs/generic-agent-integration.md 中说明后续如何映射到 GenericAgent mykey.py。

5. 前端：
- 运行模式增加选择：
  - Mock
  - GenericAgent
- 如果 vendor/GenericAgent 不存在，GenericAgent 模式置灰，并提示先安装。

6. 安全：
- GenericAgent 模式默认只允许访问当前项目 workspace。
- 不允许直接传入危险 shell 命令。
- README 中明确 GenericAgent 具备本地执行能力，启用前需确认风险。
```

---

## 13. 第三轮 Codex 提示词：模型配置打通

```text
请在 Mini Harness 中进一步打通模型配置与 GenericAgent。

要求：

1. 保留 Mini Harness 的项目级模型配置。
2. 根据用户选择的模型配置，生成 GenericAgent 可使用的配置文件。
3. 优先支持 OpenAI Compatible 模式：
- DeepSeek
- 通义千问
- OpenAI Compatible gateway

4. 不要在前端显示完整 API Key。
5. 不要把 API Key 写入日志。
6. 新增 docs/model-config.md，说明：
- Mini Harness 模型配置字段
- 如何映射到 GenericAgent 配置
- DeepSeek 示例
- 通义示例
- OpenAI Compatible 示例
```

---

## 14. 第四轮 Codex 提示词：技能管理打通

```text
请在 Mini Harness 中打通技能管理与 GenericAgent。

要求：

1. Mini Harness 技能分三类：
- local
- generic_agent
- clawhub_imported

2. 在 workspace/global_skills 下创建示例技能：
- ppt_writer
- doc_summary
- html_slide

每个技能目录包含：
- SKILL.md
- manifest.yaml

3. 项目可以启用某个技能。
4. 运行任务时，把已选择技能信息写入：
- selected_skill.json
- generic_agent_input.md

5. 对 clawhub_imported 技能：
- 默认 disabled
- risk_level 默认 medium 或 high
- 需要人工启用

6. 前端技能面板支持：
- 查看技能
- 启用/禁用
- 查看 SKILL.md
- 查看 manifest.yaml
```

---

## 15. 第五轮 Codex 提示词：PPT 工作流

```text
请为 Mini Harness 增加第一个业务场景：PPT 生成工作流。

注意：
不要自己重写 GenericAgent。
PPT 工作流应作为一个 skill，交给 GenericAgent 或 MockGenericAgentRunner 执行。

要求：

1. 创建 workspace/global_skills/ppt_writer：
- SKILL.md
- manifest.yaml
- examples/
- templates/

2. SKILL.md 说明：
- 用于生成领导汇报、技术方案、项目建议书、标书材料、咨询风格 PPT
- 执行步骤：
  1. 理解主题和汇报对象
  2. 生成 storyline
  3. 生成页级大纲
  4. 匹配模板
  5. 生成 HTML 或 PPTX
  6. 渲染截图检查
  7. 输出 PPTX / PDF / PNG / execution_report.md

3. Mock 模式下，选择 ppt_writer 后生成：
- storyline.md
- slide_outline.md
- slides_mock.html
- execution_report.md

4. 前端：
- 文件产物 Tab 支持预览 slides_mock.html
- 展示 PPT 工作流执行步骤

5. 后续 GenericAgent 模式下：
- 把 ppt_writer 的 SKILL.md 作为上下文提供给 GenericAgent
```

---

## 16. 第六轮 Codex 提示词：桌面版预留

```text
请为 Mini Harness 增加桌面版预留能力，但不要现在打包。

要求：

1. 新增 docs/desktop-packaging.md。
2. 说明两条路线：
- Electron：适合快速内部演示
- Tauri：适合长期轻量正式版

3. 前端产物区预留按钮：
- 打开
- 下载
- 复制路径
- 打开所在文件夹

4. Web 版中：
- 下载可用
- 复制路径可用
- 打开和打开所在文件夹置灰，提示“桌面版可用”

5. 后端预留：
- /api/artifacts/{artifact_id}/path
只返回相对路径，不返回敏感绝对路径。

6. docs/desktop-packaging.md 说明：
- 桌面版启动本地 FastAPI
- 桌面版加载前端
- 桌面版调用系统能力打开文件和文件夹
```

---

## 17. README 启动命令

最终 README 至少包含：

```markdown
# Mini Harness

Mini Harness is a lightweight local Web/Core shell around GenericAgent.

It does not reimplement GenericAgent.  
GenericAgent will be introduced under `vendor/GenericAgent`.

## Backend

```bash
cd server
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8787
```

Windows PowerShell:

```powershell
cd server
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8787
```

## Frontend

```bash
cd apps/web
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

Backend:

```text
http://127.0.0.1:8787
```

## Install GenericAgent later

```bash
git clone https://github.com/lsdefine/GenericAgent.git vendor/GenericAgent
```

or:

```bash
git submodule add https://github.com/lsdefine/GenericAgent.git vendor/GenericAgent
```
```

---

## 18. 验收清单

### 18.1 v0.1 功能验收

```text
[ ] 后端可以启动
[ ] 前端可以启动
[ ] 可以创建项目
[ ] 可以切换项目
[ ] 可以上传文件
[ ] 可以新增模型配置
[ ] 可以新增技能配置
[ ] 可以新增项目记忆
[ ] 可以输入任务并运行
[ ] MockGenericAgentRunner 能写入 run_events
[ ] 右侧上方能展示运行过程
[ ] 能生成 generic_agent_input.md
[ ] 能生成 execution_report.md
[ ] 能生成 mock_result.txt
[ ] 产物 Tab 能展示文件
[ ] 可以下载产物
[ ] 日志 Tab 能看到 GenericAgent mock 输出
```

### 18.2 GenericAgent 集成准备验收

```text
[ ] vendor/GenericAgent 目录存在
[ ] docs/generic-agent-integration.md 存在
[ ] generic_agent_runner.py 中有 GenericAgentRunner 抽象
[ ] generic_agent_runner.py 中有 MockGenericAgentRunner
[ ] generic_agent_runner.py 中有 SubprocessGenericAgentRunner 占位
[ ] README 说明后续如何 clone GenericAgent
```

### 18.3 安全验收

```text
[ ] 上传文件保存在 workspace/projects/{project_id}/input/
[ ] 运行文件保存在 workspace/projects/{project_id}/runs/{run_id}/
[ ] 产物保存在 workspace/projects/{project_id}/artifacts/{run_id}/
[ ] 后端阻止 ../ 路径穿越
[ ] API Key 返回前端时脱敏
[ ] 日志中不出现 API Key
[ ] v0.1 不执行真实 shell 命令
[ ] v0.1 不真实运行 GenericAgent
```

---

## 19. 极简版 Codex 提示词

如果不想复制长提示词，可以使用这个短版。

```text
请开发 Mini Harness v0.1。

注意：不要重新开发 GenericAgent。
GenericAgent 后续直接作为开源代码引入到 vendor/GenericAgent。
Mini Harness 只做 GenericAgent 的 Web 工作台外壳和项目化管理。

技术栈：
- Frontend: React + Vite + TypeScript
- Backend: FastAPI + SQLite
- Storage: workspace/
- Runtime: MockGenericAgentRunner first，预留 SubprocessGenericAgentRunner

页面：
- 左侧：项目、工具、技能、模型、日志、记忆、产物
- 右侧上方：运行过程、文件产物、日志、记忆、模型请求
- 右侧下方：任务输入框、上传文件、模型选择、技能选择、运行/停止

后端：
实现项目、文件、模型、技能、记忆、运行、事件流、产物 API。

v0.1：
- 不真实运行 GenericAgent
- 不执行 shell
- 使用 MockGenericAgentRunner 模拟 GenericAgent 执行
- 生成 generic_agent_input.md、execution_report.md、mock_result.txt
- 展示运行过程和产物

后续：
- 通过 vendor/GenericAgent 引入 https://github.com/lsdefine/GenericAgent
- 用 SubprocessGenericAgentRunner 调用 GenericAgent
- 捕获 stdout/stderr/logs
- 收集产物

请完成代码、README 和 docs，并保证前后端可以本地启动。
```

---

## 20. 最终路线图

### v0.1：Mini Harness Web 外壳

```text
Web UI
项目管理
文件上传
模型配置
技能配置
记忆
MockGenericAgentRunner
运行事件流
日志
产物
```

### v0.2：真实引入 GenericAgent

```text
vendor/GenericAgent
SubprocessGenericAgentRunner
stdout/stderr 捕获
GenericAgent 日志展示
产物收集
```

### v0.3：模型配置打通

```text
Mini Harness 模型配置
GenericAgent 配置映射
DeepSeek
通义千问
OpenAI Compatible
```

### v0.4：技能打通

```text
本地技能
GenericAgent skill
ClawHub imported skill
技能启用/禁用
技能风险等级
```

### v0.5：PPT 生成工作流

```text
ppt_writer skill
storyline
slide outline
html slide
pptx export
render check
```

### v0.6：桌面版

```text
Electron / Tauri
双击启动
打开文件
打开所在文件夹
系统托盘
本地配置
```

---

## 21. 关键结论

本方案的核心是：

```text
不要重写 GenericAgent。
不要一开始做完整 OpenClaw。
先做一个 GenericAgent 的可视化项目工作台。
```

也可以理解为：

```text
GenericAgent 是发动机。
Mini Harness 是驾驶舱、仪表盘、项目空间和文件管理器。
```

先做壳子，后接内核，最简单，也最稳。
