from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.agents.base import Agent
from src.orchestrator.state import PipelineState, PipelineStep
from src.services.cache import ArtifactCache
from src.services.config_loader import ConfigLoader
from src.services.output_parser import parse_json_safe
from src.services.schema_validator import SchemaValidator


class Pipeline:
    """Простой оркестратор со стейт-машиной и последовательными шагами."""

    def __init__(
        self,
        agents: Dict[PipelineStep, Agent],
        cache: Optional[ArtifactCache] = None,
        state_path: str = "data/state.json",
    ):
        self.agents = agents
        self.cache = cache or ArtifactCache()
        self.state_path = state_path
        self.state = PipelineState.from_file(state_path)
        self.order: List[PipelineStep] = [
            PipelineStep.SPEC,
            PipelineStep.OUTLINE,
            PipelineStep.STYLE,
            PipelineStep.DRAFTING,
            PipelineStep.MATH_CHECK,
            PipelineStep.PEDAGOGY,
            PipelineStep.POLISH,
            PipelineStep.FIGURE_DESIGN,
            PipelineStep.FIGURE_RENDER,
            PipelineStep.LATEX_BUILD,
            PipelineStep.PROJECT_PACKAGER,
            PipelineStep.CROSSREF,
            PipelineStep.PDF_BUILD,
            PipelineStep.FIGURE_GUARD,
            PipelineStep.LAYOUT_GUARD,
            PipelineStep.CONSISTENCY,
            PipelineStep.DONE,
        ]
        self.config_loader = ConfigLoader(base_dir="configs")
        self.thresholds = self.config_loader.load("thresholds.yaml") if self.config_loader else {}
        self.paths = self.config_loader.load("paths.yaml") if self.config_loader else {}
        schemas_dir = self.paths.get("schemas_dir", "schemas") if isinstance(self.paths, dict) else "schemas"
        try:
            self.schema_validator = SchemaValidator(schemas_dir=schemas_dir)
        except Exception:
            self.schema_validator = None
        self.schema_map = {
            PipelineStep.SPEC: "book_spec.schema.json",
            PipelineStep.OUTLINE: "book_outline.schema.json",
            PipelineStep.STYLE: "style_guide.schema.json",
            PipelineStep.DRAFTING: "section_draft.schema.json",
            PipelineStep.FIGURE_DESIGN: "figure_specs.schema.json",
            PipelineStep.FIGURE_RENDER: "figure_render.schema.json",
            PipelineStep.LATEX_BUILD: "latex_build.schema.json",
            PipelineStep.PROJECT_PACKAGER: "latex_project.schema.json",
            PipelineStep.CROSSREF: "crossref.schema.json",
            PipelineStep.PDF_BUILD: "pdf_build.schema.json",
            PipelineStep.FIGURE_GUARD: "guard_issues.schema.json",
            PipelineStep.LAYOUT_GUARD: "guard_issues.schema.json",
            PipelineStep.CONSISTENCY: "guard_issues.schema.json",
        }
        self.section_steps = {
            PipelineStep.DRAFTING,
            PipelineStep.MATH_CHECK,
            PipelineStep.PEDAGOGY,
            PipelineStep.POLISH,
            PipelineStep.FIGURE_DESIGN,
            PipelineStep.FIGURE_RENDER,
            PipelineStep.LATEX_BUILD,
        }

    def run(self, context: Optional[dict] = None) -> None:
        context = context or {}
        context.setdefault("thresholds", self.thresholds)
        context.setdefault("paths", self.paths)
        iteration_limit = int(self.thresholds.get("iterations", {}).get("pipeline_max_passes", 2))
        section_limit = int(self.thresholds.get("iterations", {}).get("section_rewrite_limit", 3))
        while self.state.step != PipelineStep.DONE:
            step = self.state.step
            agent = self.agents.get(step)
            if agent is None:
                self.state.step = self._next_step(step)
                self.state.save(self.state_path)
                continue
            payload = self.state.artifacts

            # Кэш: пропускаем шаг, если есть сохранённый результат и нет грязных секций для секционных шагов.
            cache_key = f"{step.value}-{self.cache.make_key(payload)}"
            can_use_cache = context.get("use_cache", True)
            if can_use_cache and self._cache_allowed(step):
                cached = self.cache.get(cache_key)
                if cached is not None and not (self.state.dirty_sections and step in self.section_steps):
                    self.state.artifacts[step.value] = cached
                    self.state.step = self._next_step(step)
                    self.state.save(self.state_path)
                    continue

            # schema hint для LLM retries
            schema_name = self.schema_map.get(step)
            run_context = dict(context)
            if schema_name:
                run_context["schema_hint"] = schema_name

            result = agent.run(payload=payload, context=run_context)
            self.state.artifacts[step.value] = result.output
            validation_issues = self._validate_output(step, result.output)
            issues = self._extract_issues(result)
            if validation_issues:
                issues = (issues or []) + validation_issues
            if issues:
                self.state.artifacts[f"{step.value}_issues"] = issues
                if self._has_blockers(issues):
                    self.state.save(self.state_path)
                    break
                dirty_sections = self._mark_dirty_sections(issues)
                if self._should_rewind(step, issues, iteration_limit, section_limit, dirty_sections):
                    self._increment_rewind(step, dirty_sections)
                    self.state.step = self._rewind_to(step)
                    self.state.save(self.state_path)
                    continue
            # Сохраняем в кэш успешный результат
            if can_use_cache and self._cache_allowed(step):
                self.cache.set(cache_key, result.output)
            self.state.step = self._next_step(step)
            self.state.save(self.state_path)

    def _next_step(self, current: PipelineStep) -> PipelineStep:
        idx = self.order.index(current)
        if idx + 1 >= len(self.order):
            return PipelineStep.DONE
        return self.order[idx + 1]

    def _has_blockers(self, issues: Any) -> bool:
        def iter_issues(obj: Any):
            if isinstance(obj, dict):
                for v in obj.values():
                    if isinstance(v, list):
                        for item in v:
                            yield item
            elif isinstance(obj, list):
                for item in obj:
                    yield item

        for item in iter_issues(issues):
            if not isinstance(item, dict):
                continue
            severity = item.get("severity")
            if severity in {"blocker", "major"}:
                return True
        return False

    def _extract_issues(self, result: Any) -> Optional[Any]:
        if result is None:
            return None
        if hasattr(result, "issues") and result.issues:
            return result.issues
        if hasattr(result, "output"):
            out = result.output
            if isinstance(out, dict) and "issues" in out:
                return out.get("issues")
            if isinstance(out, str):
                parsed = parse_json_safe(out)
                if isinstance(parsed, dict) and "issues" in parsed:
                    return parsed.get("issues")
        return None

    def _should_rewind(
        self,
        step: PipelineStep,
        issues: Any,
        iteration_limit: int,
        section_limit: int,
        dirty_sections: Optional[Dict[str, bool]] = None,
    ) -> bool:
        count_global = self.state.rewinds.get(step.value, 0)
        if count_global >= iteration_limit:
            return False
        if dirty_sections:
            # проверяем секционные лимиты
            for sec_id in dirty_sections:
                if self.state.section_rewinds.get(sec_id, 0) >= section_limit:
                    return False
        severities = list(self._iter_issue_severities(issues))
        if not severities:
            return False
        return True

    def _rewind_to(self, step: PipelineStep) -> PipelineStep:
        mapping = {
            PipelineStep.MATH_CHECK: PipelineStep.DRAFTING,
            PipelineStep.PEDAGOGY: PipelineStep.DRAFTING,
            PipelineStep.POLISH: PipelineStep.DRAFTING,
            PipelineStep.FIGURE_DESIGN: PipelineStep.DRAFTING,
            PipelineStep.FIGURE_RENDER: PipelineStep.FIGURE_DESIGN,
            PipelineStep.LATEX_BUILD: PipelineStep.DRAFTING,
            PipelineStep.PROJECT_PACKAGER: PipelineStep.LATEX_BUILD,
            PipelineStep.CROSSREF: PipelineStep.LATEX_BUILD,
            PipelineStep.PDF_BUILD: PipelineStep.PROJECT_PACKAGER,
            PipelineStep.FIGURE_GUARD: PipelineStep.FIGURE_RENDER,
            PipelineStep.LAYOUT_GUARD: PipelineStep.LATEX_BUILD,
            PipelineStep.CONSISTENCY: PipelineStep.OUTLINE,
        }
        return mapping.get(step, step)

    def _increment_rewind(self, step: PipelineStep, dirty_sections: Optional[Dict[str, bool]] = None) -> None:
        self.state.rewinds[step.value] = self.state.rewinds.get(step.value, 0) + 1
        if dirty_sections:
            for sec_id in dirty_sections:
                self.state.section_rewinds[sec_id] = self.state.section_rewinds.get(sec_id, 0) + 1

    def _iter_issue_severities(self, issues: Any):
        def iter_items(obj: Any):
            if isinstance(obj, dict):
                for v in obj.values():
                    if isinstance(v, list):
                        for item in v:
                            yield item
                    elif isinstance(v, dict):
                        yield v
            elif isinstance(obj, list):
                for item in obj:
                    yield item

        for item in iter_items(issues):
            if isinstance(item, dict):
                sev = item.get("severity")
                if sev:
                    yield sev

    def _mark_dirty_sections(self, issues: Any) -> Dict[str, bool]:
        dirty: Dict[str, bool] = {}

        def scan(obj: Any):
            if isinstance(obj, dict):
                loc = obj.get("location")
                if isinstance(loc, str) and loc:
                    dirty[loc] = True
                for v in obj.values():
                    scan(v)
            elif isinstance(obj, list):
                for item in obj:
                    scan(item)

        scan(issues)
        # если issues нет location, не помечаем
        if dirty:
            self.state.dirty_sections.update(dirty)
        return dirty

    def _cache_allowed(self, step: PipelineStep) -> bool:
        # кешируем все шаги, кроме DONE
        return step != PipelineStep.DONE

    def _validate_output(self, step: PipelineStep, output: Any) -> Optional[Any]:
        if self.schema_validator is None:
            return None
        schema_name = self.schema_map.get(step)
        if not schema_name:
            return None
        # Если output был JSON-строкой, попробуем распарсить
        data = output
        if isinstance(output, str):
            parsed = parse_json_safe(output)
            if parsed is not None:
                data = parsed
        if data is None:
            return [{"id": "schema_error", "severity": "major", "msg": "Empty output", "location": ""}]
        errors = self.schema_validator.validate(schema_name, data)
        return errors if errors else None
