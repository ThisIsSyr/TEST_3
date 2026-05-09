# DeepCodeResearch-MS

面向赛题「复杂代码生成 / DeepCodeResearch」的一个**可运行、可测试**的 Python 参考实现：多格式文档摄入 → 轻量混合检索与分层上下文 → **Planner / Researcher / Architect / Coder / Verifier / Critic** 多智能体流水线 → 生成小型仓级代码 → **pytest + ruff** 验证与有限次 **RepairLoop** → **SQLite 可观测 trace** 与 **Human-in-the-loop** 闸口。默认 **FakeLLM** 保证 pytest 不访问真实大模型。

## 1. 项目简介

- **定位**：借鉴 MS-Agent「规划 / 执行 / 记忆 / 工具」解耦思想，强调 **RAG + 记忆 + MCP 工具扩展面**，而不是单一 prompt 包装。
- **默认 LLM**：`FakeLLM`（关键词/Agent 名驱动、确定性 JSON），用于 CI 与本地演示。
- **可选后端**：`OpenAILLMAdapter`（`OPENAI_API_KEY`）、`MSAgentLLMAdapter`（需自行安装并对接 `ms-agent`）。

## 2. 架构图（ASCII）

```
                    +-------------------+
                    |   HumanGate       |
                    | (approve/edit/    |
                    |  reject)          |
                    +---------+---------+
                              |
  Docs (pdf/docx/pptx/txt/img)+----> Ingestion ----> MemoryIndex (hybrid)
                              |                           |
                              v                           v
                     +--------+--------+        +---------+---------+
                     |   PlannerAgent  |        | ResearcherAgent   |
                     |  (DAG / tasks)  |<-------+ (RAG brief)       |
                     +--------+--------+        +---------+---------+
                              |
                              v
                     +--------+--------+
                     | ArchitectAgent  |
                     | (modules/API)   |
                     +--------+--------+
                              |
                              v
                     +--------+--------+
                     |   CoderAgent    |----> RepoPlan / files
                     +--------+--------+
                              |
                              v
                     +--------+--------+
                     | VerifierAgent   |---> pytest / ruff
                     +--------+--------+
                              | fail
                              v
                     +--------+--------+
                     |  RepairLoop     |---> Coder minimal patch
                     +--------+--------+
                              |
                              v
                     TraceStore (SQLite) + report.json
```

## 3. 安装

要求 **Python 3.11+**。

```bash
cd deepcoderesearch_ms
pip install -e ".[dev]"
```

可选文档解析依赖：

```bash
pip install -e ".[loaders]"
```

## 4. 快速开始

```bash
# 文档摄入（打印 chunk 统计）
deepcoderesearch ingest examples/mini_docqa/input_docs

# 仅查看规划输出（DAG 文本）
deepcoderesearch plan --goal "Generate a mini doc QA service"

# 完整流水线（默认 FakeLLM）
deepcoderesearch run --goal "Generate a mini doc QA service" ^
  --docs examples/mini_docqa/input_docs --output runs/demo

# 查看报告
deepcoderesearch report runs/demo

# 工具列表
deepcoderesearch tools list
```

（PowerShell 下可将 `^` 换为行末反引号 `` ` `` 或直接一行输入。）

## 5. CLI 示例

见上一节。可用 `--state-db path.sqlite` 将运行状态与 trace 写入指定 SQLite。

## 6. API 示例

启动（示例端口 `8765`）：

```bash
python -m deepcoderesearch.main
# 或
uvicorn deepcoderesearch.api.server:create_app --factory --port 8765
```

- `POST /runs` body: `{"goal":"...","docs_dir":"examples/mini_docqa/input_docs","output_dir":"runs/api-demo"}`
- `GET /runs/{run_id}`
- `GET /runs/{run_id}/trace`
- `GET /tools`
- `POST /human-decisions` body: `{"key":"architecture_review","action":"approve"}`

> 说明：`WebHumanGate` 使用 `tool_name` 作为决策 key（例如架构评审步使用 `architecture_review`）。

## 7. 如何接入真实 LLM

1. 设置环境变量 `OPENAI_API_KEY`（以及可选 `OPENAI_API_BASE`）。
2. 在代码中构造 `OpenAILLMAdapter()` 并传入 `Orchestrator(llm=...)`，或扩展 `cli._llm_from_env()`。
3. **禁止**在仓库中硬编码 API Key；一律走环境变量。

## 8. 如何接入 ModelScope MCP Server

1. 在 `configs/tools.yaml` 的 `mcp.servers` 下增加服务器描述（`name` / `transport` / `url` 等），**不要**写入密钥。
2. 通过 `MCPClientTool` 进行对接：
   - `{"op":"connect","server":{...}}`
   - `{"op":"list_tools"}`
   - `{"op":"call_tool","name":"...","arguments":{...}}`
3. 当前仓库提供**清晰接口与 stub 实现**；生产环境请替换为真实 MCP 传输（stdio / SSE / HTTP）与鉴权。
4. ModelScope 侧请在其 MCP 文档中获取官方 Server 启动方式，将 base URL / token 通过环境变量注入客户端扩展层（不在本仓库硬编码）。

## 9. Human-in-the-loop

- `HumanGate` + `PolicyConfig`：对 **execute / write / network** 等权限缺省要求人工策略函数 `ask_fn` 返回 `approve | edit | reject`。
- `FakeHumanGate`：测试用，可用 `deny_tools` 精确拒绝某些工具名。
- **只读**（`PermissionLevel.read`）路径默认不触发审批，满足「低风险只读自动通过」。

## 10. 评估指标（建议）

- **任务成功率**：`report.json` 中 `verification.passed`。
- **修复代价**：`repair_iterations`。
- **检索相关性**：Hybrid retriever keyword + fake embedding score（可替换为真实向量库）。
- **Trace Completeness**：`GET /runs/{id}/trace` 步骤覆盖率与错误字段。

## 11. 面试讲解要点（可用于答辩）

1. **为什么不是 prompt wrapper？**  
   DAG 任务规划 + 结构化制品（ResearchBrief / ArchitectureSpec / RepoPlan / VerificationReport）+ 独立于 LLM 的验证与维修闭环。
2. **插件化**：`ToolRegistry` + `HookBus`（`pre_planner` / `post_planner` / `workflow_*`）+ 可选 MCP / OpenAPI 解析工具。
3. **可测试性**：`FakeLLM` + 不触网的 `WebSearchTool(fake=True)` + pytest 全链路 smoke。
4. **可观测性**：每步 `TraceEntry` 落入 SQLite，可对接外部 observability。
5. **与人类协作**：高风险工具默认闸门；API 写入 `human-decisions`。

## 开发

```bash
ruff check src tests
python -m pytest -q
```

## 许可证

Apache-2.0（见 `pyproject.toml`）。
