# Technical SEO Audit Pipeline (Cursor)

Оркестратор полного технического SEO-аудита для **Cursor Agent** и **Cloud Agents**.

## Быстрый старт

1. Откройте репозиторий в Cursor.
2. В чате: `/seo-audit https://example.com/` или «Проведи технический SEO-аудит https://example.com/».
3. Отчёты появятся в `deliverables/<domain>_технический_аудит.{json,md,docx}`.

## Cloud Agents

1. Подключите этот репозиторий в Cursor (GitHub).
2. Откройте [cursor.com/agents](https://cursor.com/agents), выберите репо.
3. Промпт: `/seo-audit https://your-site.ru/`

Настройка окружения и секретов: [Cloud Agents dashboard](https://cursor.com/dashboard/cloud-agents).

## Структура

| Путь | Назначение |
|------|------------|
| `.cursor/skills/technical-seo-audit-pipeline/` | Оркестратор (SKILL.md) |
| `.cursor/agents/seo-*-auditor.md` | Субагенты (redirect, robots, on-page, links, UX) |
| `.cursor/agents/seo-report-assembler.md` | Сборка отчёта |
| `.cursor/commands/seo-audit.md` | Команда `/seo-audit` |

## DOCX из JSON

```bash
pip install -r .cursor/skills/technical-seo-audit-pipeline/scripts/requirements.txt
python3 .cursor/skills/technical-seo-audit-pipeline/scripts/generate-docx.py \
  --input deliverables/example_com_технический_аудит.json
```

## Disclaimer

Отчёт — перечень обнаруженных ошибок, не готовое ТЗ для исполнителей.
