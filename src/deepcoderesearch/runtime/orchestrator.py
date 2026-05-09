from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

import yaml

from deepcoderesearch.agents.architect import ArchitectAgent
from deepcoderesearch.agents.coder import CoderAgent
from deepcoderesearch.agents.critic import CriticAgent
from deepcoderesearch.agents.planner import PlannerAgent
from deepcoderesearch.agents.researcher import ResearcherAgent
from deepcoderesearch.agents.verifier import VerifierAgent
from deepcoderesearch.codegen.file_writer import write_repo_plan
from deepcoderesearch.ingestion.image_loader import ImageLoader
from deepcoderesearch.ingestion.pdf_loader import PDFLoader
from deepcoderesearch.ingestion.text_loader import TextLoader
from deepcoderesearch.llm.base import BaseLLM
from deepcoderesearch.llm.fake import FakeLLM
from deepcoderesearch.memory.state_store import SqliteStateStore
from deepcoderesearch.rag.index import InMemoryIndex
from deepcoderesearch.rag.retriever import HybridRetriever
from deepcoderesearch.runtime.human_gate import HumanGate
from deepcoderesearch.runtime.hooks import HookBus
from deepcoderesearch.runtime.trace import TraceCollector, summarize
from deepcoderesearch.runtime.workflow_state import RunPhase, WorkflowSnapshot
from deepcoderesearch.schemas.repo import RepoPlan
from deepcoderesearch.schemas.tasks import ArchitectureSpec
from deepcoderesearch.schemas.tools import PermissionLevel
from deepcoderesearch.schemas.trace import ArtifactRef
from deepcoderesearch.tools.filesystem import FileSystemTool
from deepcoderesearch.tools.mcp_client import MCPClientTool
from deepcoderesearch.tools.registry import ToolRegistry
from deepcoderesearch.tools.shell import ShellTool
from deepcoderesearch.tools.openapi_tool import OpenAPIGeneratorTool
from deepcoderesearch.tools.web_search import WebSearchTool
from deepcoderesearch.verification.repair_loop import RepairLoop
from deepcoderesearch.verification.test_runner import TestRunner


def _pick_loader(path: Path):
    suf = path.suffix.lower()
    if suf in ImageLoader.IMG_EXT:
        return ImageLoader()
    if suf == ".pdf":
        return PDFLoader()
    if suf == ".docx":
        from deepcoderesearch.ingestion.docx_loader import DocxLoader

        return DocxLoader()
    if suf == ".pptx":
        from deepcoderesearch.ingestion.pptx_loader import PptxLoader

        return PptxLoader()
    tl = TextLoader()
    if suf in tl.EXT or suf == "":
        return tl
    return tl


class Orchestrator:
    """Multi-agent workflow with traces, gates, verification, optional repair."""

    def __init__(
        self,
        llm: BaseLLM | None = None,
        human_gate: HumanGate | None = None,
        state_db: Path | None = None,
        max_repair_iterations: int = 3,
    ) -> None:
        self.llm = llm or FakeLLM()
        self.human_gate = human_gate  # architecture review handled inline if None -> auto
        cfg_path = Path(__file__).resolve().parents[3] / "configs" / "default.yaml"
        mr = max_repair_iterations
        ctx_budget = 12_000
        if cfg_path.is_file():
            data = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
            mr = data.get("runtime", {}).get("max_repair_iterations", mr)
            ctx_budget = data.get("runtime", {}).get("context_budget_chars", ctx_budget)
        self.max_repair_iterations = mr
        self.context_budget_chars = ctx_budget

        db = state_db or Path.home() / ".deepcoderesearch" / "state.sqlite"
        self.store = SqliteStateStore(db)
        self.tracer = TraceCollector(self.store)

        self.planner = PlannerAgent(self.llm)
        idx = InMemoryIndex()
        self.retriever = HybridRetriever(idx)
        self._index_ref = idx
        self.researcher = ResearcherAgent(self.llm, self.retriever)

        self.architect = ArchitectAgent(self.llm)
        self.coder = CoderAgent(self.llm)
        self.runner = TestRunner()
        self.verifier = VerifierAgent(self.llm, self.runner)
        self.critic = CriticAgent(self.llm)
        self.hooks = HookBus()

    def ingest_folder(self, folder: Path) -> list[str]:
        chunks: list = []
        summaries: list[str] = []
        for p in sorted(folder.rglob("*")):
            if not p.is_file():
                continue
            loader = _pick_loader(p)
            for c in loader.load(p):
                chunks.append(c)
                if c.summary:
                    summaries.append(c.summary)
        self._index_ref.add_documents(chunks)
        return summaries

    def run_workflow(self, *, goal: str, docs_dir: Path, output_dir: Path, run_id: str | None = None) -> dict:
        run_id = run_id or str(uuid4())
        wf = WorkflowSnapshot(run_id=run_id, goal=goal, output_dir=output_dir)

        self.hooks.emit("workflow_start", {"run_id": run_id, "goal": goal})

        summaries = self.ingest_folder(docs_dir)
        wf.touch(RunPhase.ingest)
        self.tracer.emit(
            run_id=run_id,
            step_name="ingest",
            input_summary=summarize({"docs_dir": str(docs_dir)}),
            output_summary=f"n_summaries={len(summaries)}",
            artifacts=[ArtifactRef(kind="dir", path=str(docs_dir))],
        )
        wf.touch(RunPhase.index_build)
        self.tracer.emit(
            run_id=run_id,
            step_name="build_index",
            input_summary="chunks",
            output_summary=f"n_chunks={len(self._index_ref.chunks)}",
        )

        self.hooks.emit("pre_planner", {"run_id": run_id})
        plan = self.planner.run(goal, summaries)
        self.hooks.emit("post_planner", {"run_id": run_id})
        wf.touch(RunPhase.plan)
        self.tracer.emit(
            run_id=run_id,
            step_name="planner",
            input_summary=summarize({"goal": goal}),
            output_summary=summarize(plan),
            llm_calls=[],
        )

        brief = self.researcher.run(plan, extra_query=goal)
        wf.touch(RunPhase.research)
        self.tracer.emit(run_id=run_id, step_name="researcher", input_summary="task plan", output_summary=summarize(brief))

        arch: ArchitectureSpec = self.architect.run(brief)
        wf.touch(RunPhase.architect)
        self.tracer.emit(run_id=run_id, step_name="architect", input_summary="brief", output_summary=summarize(arch))

        if self.human_gate:
            self.human_gate.check_tool(
                "architecture_review",
                PermissionLevel.write,
                {"spec": arch.model_dump()},
            )

        repo_plan: RepoPlan = self.coder.run(arch)
        wf.touch(RunPhase.codegen)
        self.tracer.emit(run_id=run_id, step_name="coder", input_summary="architecture", output_summary="repo plan")

        output_dir.mkdir(parents=True, exist_ok=True)
        write_repo_plan(output_dir, repo_plan)

        repair = RepairLoop(self.coder, self.runner, max_iterations=self.max_repair_iterations)

        def verify_fn(repo_path: Path):
            return self.verifier.run(repo_path)

        report, final_plan, iters = repair.run(output_dir, repo_plan, arch, verify_fn)
        wf.touch(RunPhase.verify)
        self.tracer.emit(
            run_id=run_id,
            step_name="verifier",
            input_summary=str(output_dir),
            output_summary=summarize(report),
        )
        if iters:
            self.tracer.emit(
                run_id=run_id,
                step_name="repair_loop",
                input_summary=f"iterations={iters}",
                output_summary=summarize(report),
            )

        critic = self.critic.run(goal, artifacts_summary=summarize(final_plan))
        final = {
            "run_id": run_id,
            "goal": goal,
            "passed": report.passed,
            "repair_iterations": iters,
            "verification": report.model_dump(),
            "critic": critic.model_dump(),
            "output_dir": str(output_dir.resolve()),
        }
        report_path = output_dir / "report.json"
        report_path.write_text(json.dumps(final, ensure_ascii=False, indent=2), encoding="utf-8")
        wf.touch(RunPhase.report)
        self.tracer.emit(run_id=run_id, step_name="report", input_summary="final", output_summary=summarize(final))
        self.store.upsert_run(run_id, "completed" if report.passed else "failed", final)
        self.hooks.emit("workflow_end", {"run_id": run_id, "passed": report.passed})
        return final


def build_default_tool_registry(root: Path) -> ToolRegistry:
    reg = ToolRegistry()
    reg.register(FileSystemTool(root))
    reg.register(ShellTool(root))
    reg.register(WebSearchTool(fake=True))
    reg.register(MCPClientTool())
    reg.register(OpenAPIGeneratorTool())
    return reg
