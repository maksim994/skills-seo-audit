#!/usr/bin/env python3
"""Generate Bitrix developer TZ DOCX from structured JSON."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from docx import Document
from docx.shared import Pt


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    doc.add_heading(text, level=level)


def add_para(doc: Document, text: str, bold: bool = False) -> None:
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(11)


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        doc.add_paragraph(item, style="List Bullet")


def build_doc(data: dict) -> Document:
    doc = Document()
    add_heading(doc, data["title"], level=0)
    add_para(doc, f"Сайт: {data['site_url']}")
    add_para(doc, f"CMS: {data.get('cms', '1C-Bitrix')}")
    add_para(doc, f"Дата: {data['audit_date']}")
    add_para(doc, f"Основание: {data.get('based_on', 'технический SEO-аудит')}")

    add_heading(doc, "Цель", level=1)
    add_para(doc, data["goal"])

    add_heading(doc, "Область работ", level=1)
    add_para(doc, data["scope"])

    add_heading(doc, "Вне scope", level=1)
    add_bullets(doc, data.get("out_of_scope", []))

    for priority in ("P0", "P1"):
        tasks = [t for t in data["tasks"] if t["priority"] == priority]
        if not tasks:
            continue
        add_heading(doc, f"Задачи {priority}", level=1)
        for i, task in enumerate(tasks, 1):
            add_heading(doc, f"{priority}-{i}. {task['title']}", level=2)
            add_para(doc, "Проблема:", bold=True)
            add_para(doc, task["problem"])
            add_para(doc, "Решение (Bitrix):", bold=True)
            add_bullets(doc, task["solution"])
            if task.get("files"):
                add_para(doc, "Файлы / зоны:", bold=True)
                add_bullets(doc, task["files"])
            if task.get("examples"):
                add_para(doc, "Примеры:", bold=True)
                add_bullets(doc, task["examples"])
            add_para(doc, "Критерии приёмки:", bold=True)
            add_bullets(doc, task["acceptance"])

    add_heading(doc, "Чеклист проверки после релиза", level=1)
    add_bullets(doc, data.get("qa_checklist", []))

    add_heading(doc, "Ссылки", level=1)
    add_bullets(doc, data.get("references", []))

    return doc


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    doc = build_doc(data)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    doc.save(args.output)
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
