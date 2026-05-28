# Technical SEO Audit Pipeline (Cursor)

Оркестратор полного технического SEO-аудита для **Cursor Agent** и **Cloud Agents**.

## Быстрый старт

1. Откройте репозиторий в Cursor.
2. В чате: `/seo-audit https://example.com/` или «Проведи технический SEO-аудит https://example.com/».
3. Отчёты появятся в `deliverables/<domain>_технический_аудит.{json,md,docx}`.

## Cloud Agents

Репозиторий: **https://github.com/maksim994/skills-seo-audit** (ветка `main`).

### Если репо не видно в dashboard

Переподключение в Cursor **не всегда** обновляет доступ GitHub App. Сделайте на **github.com**:

1. [github.com/settings/installations](https://github.com/settings/installations) → приложение **Cursor** → **Configure**
2. **Repository access** → «All repositories» **или** явно добавьте `skills-seo-audit`
3. Сохраните, подождите 1–2 мин, обновите [cloud-agents dashboard](https://cursor.com/dashboard/cloud-agents)

В поиске вводите `skills-seo-audit` (не `seo-audit`).

### Запуск без Environment

На [cursor.com/agents](https://cursor.com/agents) → New Agent → выберите репозиторий вручную → промпт `/seo-audit https://your-site.ru/`

Настройка окружения: [Cloud agent setup](https://cursor.com/docs/cloud-agent/setup).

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
