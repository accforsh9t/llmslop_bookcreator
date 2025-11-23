#!/usr/bin/env bash
set -euo pipefail

# Мок-скрипт сборки PDF: создаёт фиктивный лог и путь PDF.
OUTPUT_DIR="${1:-data/artifacts}"
mkdir -p "$OUTPUT_DIR"
LOG_PATH="$OUTPUT_DIR/build.log"
PDF_PATH="$OUTPUT_DIR/book.pdf"

echo "This is a mock build log. No real LaTeX build was performed." > "$LOG_PATH"
echo "PDF would be placed at $PDF_PATH" >> "$LOG_PATH"

touch "$PDF_PATH"

echo "build_steps:
- pdflatex main.tex
- biber main (если нужен)
- pdflatex main.tex
logs: $LOG_PATH
output_pdf: $PDF_PATH"
