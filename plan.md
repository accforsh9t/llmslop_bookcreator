# Book Generation Pipeline (AI-Orchestrated)

This plan refines the multi-agent pipeline to add clear contracts, orchestration rules, and quality gates.

## 1) Artifacts (contracts, versioned)
- `BookSpec v1`: title, audience, rigor_level, style_tone, license, primary_topics[], exclusions[], references[], output_lang, constraints (length, deadline).
- `BookOutline v1`: parts[].{id,title,goal} -> chapters[].{id,title,learning_objectives[],key_results[],exercises_expected,intro_required} -> sections[].{id,title,bullets[],figures_expected,intro,summary}.
- `StyleGuide v1`: tone_of_voice (authoritative/colloquial), notation (vectors bold, etc.), theorem env names, numbering scheme, citation style, color_palette, figure_style (fonts, line widths, dpi_min, bg rules).
- `SectionDraft v1`: section_id, blocks[] where block.type ∈ {intro, definition, theorem, lemma, proof, example, exercise, remark, note, figure_placeholder, equation}; each block carries `id`, `label`, `text` (markdown-ish), `symbols_introduced[]`, `refs[]`.
- `FigureSpecs v1`: section_id, figures[].{id, caption, intent, data_source?, palette?, size_hint, format_hint (tikz/png/svg)}.
- `LaTeXProject v1`: files[], preamble (packages, custom envs), main.tex, assets/, labels map, TOC/Bibliography settings.
- `Issues`: buckets {math, pedagogy, crossref, layout, figures, consistency, warnings}, each item: {id, severity ∈ {blocker, major, minor}, location, msg, suggested_fix?}.

## 2) Orchestration & loops
- State machine: `spec -> outline -> style -> drafting -> math_check -> pedagogy -> polish -> figure_design -> latex_build -> crossref -> pdf_build -> figure_guard + layout_guard -> consistency -> done`.
- Quality gates: blocker/major issues trigger rewrite of the originating stage; minors accumulate to polish.
- Iteration cap per section: default 3 passes between ContentAgent and Math/Pedagogy; after cap, escalate to human or mark as known_issue.
- Prioritization: math > crossref > layout > pedagogy > style. Layout/figure blockers force rebuild from LaTeX/FigureRender level.
- Caching: cache `{SectionDraft -> LaTeX}` and rendered figures; rebuild only dirty sections.

## 3) Agents (with revised scopes)
- **SpecAgent**: produce `BookSpec`.
- **OutlineAgent**: derive `BookOutline` aligned to audience/rigor; flag coverage risks.
- **StyleGuidelineAgent**: single authority on tone/notation; outputs `StyleGuide` and allowed figure palette. Pedagogy respects this.
- **ContentAgent**: emits `SectionDraft` using StyleGuide; ensures symbols are introduced.
- **MathRigorAgent**: structural checks (symbols used after intro, dangling refs, duplicate labels), quick algebra sanity via samples (when feasible), proof coherence notes → issues.math.
- **PedagogyAgent**: evaluates clarity/gradients/examples density; suggests edits but preserves StyleGuide; issues.pedagogy.
- **LanguagePolishAgent**: style-aware edits on `SectionDraft` (not raw LaTeX) to avoid breaking commands.
- **FigureDesignAgent**: proposes `FigureSpecs` respecting StyleGuide palette/line styles.
- **FigureRenderAgent**: renders (TikZ/PGFPlots or raster) + preflight (DPI, size limits); returns assets + LaTeX snippets.
- **LaTeXBuilderAgent**: converts SectionDraft + StyleGuide + FigureAssets into LaTeX blocks; no project packaging.
- **ProjectPackager**: assembles `LaTeXProject` (preamble, file split, main.tex, bib hook).
- **CrossRefAgent**: checks labels/refs (theorems, equations, figures, tables, exercises), bib entries, TODO/FIXME/??, empty environments → issues.crossref.
- **LayoutGuardAgent**: parses LaTeX logs (overfull/underfull), PDF geometry (orphans/widows, split equations, overlaps, big gaps) → issues.layout.
- **FigureGuardAgent**: PDF-level figure placement (captions near figures, margins ok, consistent style, readability) → issues.figures.
- **ConsistencyAgent**: compares BookOutline vs built content (missing sections, empty chapters, exercise/theorem counts grossly off) → issues.consistency.
- **MetadataAgent**: generates title page, abstract, TOC/LOF/LOT hooks, license page from BookSpec.
- **ChecksAgent**: runs schema validation, minimal build test, `chktex`/lacheck, link/ref lint; outputs warnings bucket.

## 4) Definition of Done
- All issues buckets have no blockers/majors; minors allowed ≤ agreed threshold (default 0).
- LaTeX build succeeds without fatal errors; log warnings limited (e.g., ≤5 overfull boxes).
- Figures meet dpi_min/style palette; no `??`, TODO, or empty envs; Outline coverage 100%.

## 5) Build/test workflow (minimal)
- Validate JSON artifacts against schemas.
- Unit: convert synthetic `SectionDraft` → LaTeX → pdf build smoke.
- Lint: `chktex`/equivalent; cross-ref lint; figure asset preflight.
- Integration: build full PDF; run LayoutGuard/FigureGuard/ConsistencyAgent.

## 6) Notes on reductions (if simplifying)
- You may merge StyleGuideline + LanguagePolish, and LaTeXBuilder + CrossRef under one pipeline stage with two subagents, but keep contracts above.

## 7) Структура репозитория (предложение)
- `src/`: `orchestrator/` (стейт-машина, роутинг задач), `agents/` (классы адаптеров OpenRouter), `services/` (кэш, валидации, LaTeX), `models/` (pydantic/датаклассы артефактов).
- `schemas/`: JSON Schema для всех артефактов (BookSpec, BookOutline, StyleGuide, SectionDraft, FigureSpecs, Issues, LaTeXProject).
- `configs/`: `env.example` (ключи), `models.yaml` (соответствие ролей и моделей OpenRouter), `thresholds.yaml` (пороги issues, лимиты итераций), `paths.yaml` (директории артефактов).
- `data/`: примеры входов/выходов (mock BookSpec/Outline/SectionDraft), фикстуры для тестов.
- `scripts/`: утилиты `validate_schemas`, `lint`, `build_pdf_mock`, `run_pipeline_mock`.
- `tests/`: юниты для конвертации/валидаций, интеграционные мок-прогоны.
- `assets/`: шаблоны LaTeX (preamble, main), базовые стили для фигур.

## 8) Оркестратор и интерфейсы
- Оркестратор: класс `Pipeline` с явной стейт-машиной; хранит `state.json` (артефакты + issues) и мапу задач → агентов → моделей.
- Интерфейс агента: `run(input, ctx) -> output, issues?`; для LLM-агентов — адаптер OpenRouter (HTTP клиент), принимает `model`, `prompt`, `temperature`, `max_tokens`; поддержка мок-режима без сети.
- Хранение секретов: только через env (`OPENROUTER_API_KEY_MAIN`, `OPENROUTER_API_KEY_CODE`, `OPENROUTER_API_KEY_VISION`), `.env` не коммитим; `env.example` без реальных ключей.
- Кэширование: файловый кэш артефактов по hash входа (SectionDraft -> LaTeX, FigureSpecs -> assets); отметка dirty при изменениях.
- Логи: `logs/` с поэтапными отчётами (issues, предупреждения, использованные модели/кредиты).

## 9) Модели OpenRouter (привязка)
- Текстовые агенты: `openai/gpt-oss-120b` (env: `OPENROUTER_API_KEY_MAIN`).
- Кодовые агенты: `x-ai/grok-code-fast-1` (env: `OPENROUTER_API_KEY_CODE`).
- Визуальные: `qwen/qwen3-vl-30b-a3b-instruct` (env: `OPENROUTER_API_KEY_VISION`).
- Конфиг `configs/models.yaml`: роли → модель → параметры (temperature, max_tokens, retries); возможность override per-run.

## 10) Тесты, линты, пайплайн
- Валидации: `jsonschema` по всем артефактам; тесты конвертации SectionDraft -> LaTeX (без реальных LLM).
- Линты: `ruff`/`flake8` для Python (если выберем Python), `chktex`/`lacheck` для LaTeX, кастомный линт для `??`/TODO.
- Моки: мок-реализации агентов, возвращающие фиксированные ответы; интеграционный прогон без сети собирает mock PDF/лог.
- CI (позже): `lint`, `test`, `schema-validate`, `pipeline-mock`.
