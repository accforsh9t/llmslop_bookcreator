# Book Creator Pipeline (Draft)

## Быстрый старт (локально, без сети)
1. Создать виртуальное окружение и установить зависимости:
   ```bash
   pip install -r requirements.txt
   ```
2. Проверить валидность схем:
   ```bash
   python scripts/validate_schemas.py
   ```
3. Прогнать мок-пайплайн:
   ```bash
   python scripts/run_pipeline_mock.py
   ```
4. Запустить пайплайн с запросом пользователя (по умолчанию dry-run):
   ```bash
   python scripts/run_pipeline_cli.py --user-request "Учебник по линейной алгебре для студентов"
   ```
   Добавьте `--reset`, чтобы стереть старый state. Для реальных вызовов выставьте `OPENROUTER_DRY_RUN=0`.
   Если не хотите реальную сборку LaTeX, передайте `--mock-build`.
5. Мок-сборка PDF/лога:
   ```bash
   bash scripts/build_pdf_mock.sh data/artifacts
   ```
6. Makefile:
   ```bash
   make lint     # ruff
   make test     # pytest
   make schemas  # проверка json схем
   make pipeline-mock
   ```
7. UI (Streamlit, демо):
   ```bash
   streamlit run app.py
   ```
   По умолчанию dry-run и мок-сборка. Заполните ключи и отключите dry-run для реальных вызовов.

## Переменные окружения
- Скопируйте `configs/env.example` в `.env` и заполните ключи:
  - `OPENROUTER_API_KEY_MAIN` — для текстовых моделей (`openai/gpt-oss-120b`)
  - `OPENROUTER_API_KEY_CODE` — для кодовых моделей (`x-ai/grok-code-fast-1`)
  - `OPENROUTER_API_KEY_VISION` — для визион моделей (`qwen/qwen3-vl-30b-a3b-instruct`)
  - `OPENROUTER_API_KEY_IMAGE` — для генерации изображений (`openai/gpt-5-image-mini`)
- `OPENROUTER_DRY_RUN=1` по умолчанию отключает реальные вызовы. Поставьте `0/false` для реальных запросов (нужны ключи и сеть).
- `LLM_PARSE_RETRIES` — число повторов при невалидном JSON (по умолчанию 2).
  - `OPENROUTER_API_KEY_VISION` — для визион моделей (`qwen/qwen3-vl-30b-a3b-instruct`)
- `OPENROUTER_API_BASE` по умолчанию `https://openrouter.ai/api/v1`.

## Конфиги
- `configs/models.yaml` — роли → модели/температура/лимиты.
- `configs/thresholds.yaml` — пороги issues, лимиты итераций.
- `configs/paths.yaml` — пути артефактов/кэша/логов.

## Что есть в коде
- Схемы артефактов: `schemas/*.schema.json`.
- Сервисы: OpenRouter-клиент (есть dry-run), кэш, загрузчик конфигов, registry моделей.
- Агенты (каркасы): Spec, Outline, StyleGuideline, Content, MathRigor, Pedagogy, LanguagePolish, FigureDesign, FigureRender, LaTeXBuilder, ProjectPackager, CrossRef, PdfBuild, FigureGuard, LayoutGuard, Consistency + базовый LLM агент.
- Оркестратор: стейт-машина, сохранение стейта, загрузка thresholds/paths, остановка на блокирующих issues.

## Что дальше
- Добавить реальные промпты/валидации и пост-обработку issues (сейчас только каркас и остановка на blockers/majors).
- Реализовать сборку/линт LaTeX, рендер фигур, интеграцию CrossRef/Layout/FigureGuard с реальными проверками.
- Настроить CI: `lint`, `test`, `schema-validate`, `pipeline-mock`.

## Реальный режим (не мок)
- Поставьте `OPENROUTER_DRY_RUN=0` и заполните API-ключи.
- Установите LaTeX инструменты: `latexmk`, `pdflatex`, `chktex` (например, `sudo apt-get install texlive-full chktex`).
- Запуск:
  ```bash
  python scripts/run_pipeline_cli.py --user-request "..." --reset --mock-build=false
  ```
- Артефакты: state — `data/state.json`, pdf/log — `data/artifacts/`, кеш — `data/cache/`.
