#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CLI-скрипт для генерации PDF из CSV + HTML-шаблона.
Плейсхолдеры в шаблоне: {{ column_name }}
"""

import csv
import os
import re
import subprocess
import platform
from pathlib import Path

try:
    from weasyprint import HTML
except ImportError:
    print("❌ Установите WeasyPrint: pip install weasyprint")
    exit(1)


# === НАСТРОЙКИ ===
CSV_FILE = "data.csv"
TEMPLATE_FILE = "template.html"
OUTPUT_DIR = Path("output")


def load_template(path: str) -> str:
    """Загружает HTML-шаблон из файла."""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def read_csv(path: str) -> list[dict]:
    """Читает CSV и возвращает список строк-словарей."""
    with open(path, "r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def render_html(template: str, row: dict) -> str:
    """
    Заменяет плейсхолдеры вида {{ key }} на значения из row.
    Поддерживает пробелы внутри скобок: {{ key }}, {{key}}, {{  key  }}.
    """
    def replacer(match):
        key = match.group(1).strip()
        return str(row.get(key, ""))

    return re.sub(r"\{\{\s*(\w+)\s*\}\}", replacer, template)


def generate_pdf(html_content: str, output_path: Path):
    """Конвертирует HTML в PDF."""
    HTML(string=html_content).write_pdf(str(output_path))


def open_file(file_path: Path):
    """Открывает PDF в системном просмотрщике."""
    system = platform.system()
    try:
        if system == "Windows":
            os.startfile(str(file_path))
        elif system == "Darwin":
            subprocess.call(["open", str(file_path)])
        else:
            subprocess.call(["xdg-open", str(file_path)])
    except Exception as e:
        print(f"⚠️  Не удалось открыть файл: {e}")


def main():
    # 1. Создаём папку output
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 2. Загружаем шаблон и данные
    template = load_template(TEMPLATE_FILE)
    rows = read_csv(CSV_FILE)

    print(f"📄 Загружено строк из CSV: {len(rows)}")

    # 3. Генерируем PDF для каждой строки
    generated_files = []
    for i, row in enumerate(rows, start=1):
        # Считаем сумму, если её нет в CSV
        if "total" not in row:
            try:
                row["total"] = f"{float(row['price']) * int(row['qty']):.2f}"
            except (ValueError, KeyError):
                row["total"] = "—"

        html = render_html(template, row)
        out_name = f"check_{i}.pdf"
        out_path = OUTPUT_DIR / out_name

        generate_pdf(html, out_path)
        print(f"  ✔  Создан: {out_path}")
        generated_files.append(out_path)

    # 4. Открываем последний сгенерированный PDF
    if generated_files:
        print(f"\n🎉 Готово! Создано файлов: {len(generated_files)}")
        open_file(generated_files[-1])


if __name__ == "__main__":
    main()