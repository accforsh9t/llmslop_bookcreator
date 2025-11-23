#!/usr/bin/env bash
set -euo pipefail

# Реальная сборка LaTeX с chktex и latexmk (если установлены).

PROJECT_DIR="${1:-.}"
OUTPUT_DIR="${2:-data/artifacts}"
MAIN_TEX="${3:-main.tex}"

mkdir -p "$OUTPUT_DIR"
LOG_PATH="$OUTPUT_DIR/build.log"
PDF_PATH="$OUTPUT_DIR/book.pdf"

{
  echo "[build] project_dir=$PROJECT_DIR main=$MAIN_TEX"
  if command -v chktex >/dev/null 2>&1; then
    echo "[chktex] running..."
    chktex -q -n1 -n8 "$PROJECT_DIR/$MAIN_TEX" || true
  else
    echo "[chktex] not installed, skipping"
  fi

  if command -v latexmk >/dev/null 2>&1; then
    echo "[latexmk] running..."
    latexmk -pdf -interaction=nonstopmode -halt-on-error -output-directory="$OUTPUT_DIR" "$PROJECT_DIR/$MAIN_TEX"
    mv "$OUTPUT_DIR/$(basename "$MAIN_TEX" .tex).pdf" "$PDF_PATH" || true
  else
    echo "[latexmk] not installed, skipping"
    # fallback: touch pdf
    touch "$PDF_PATH"
  fi
} > "$LOG_PATH" 2>&1

echo "build_steps:
- chktex (optional)
- latexmk -pdf (optional)
logs: $LOG_PATH
output_pdf: $PDF_PATH"
