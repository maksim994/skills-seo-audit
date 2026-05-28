---
name: technical-seo-audit-pipeline
description: Оркестратор полного технического SEO-аудита сайта по шаблону phsv-apteka.ru. Запускай через /seo-audit или явный @technical-seo-audit-pipeline. Делегирует проверки субагентам и собирает клиентский отчёт на русском.
disable-model-invocation: true
---

# Технический SEO-аудит (оркестратор)

## Итог

На выходе — структурированный технический SEO-отчёт на русском языке:
- **DOCX** `deliverables/<domain>_технический_аудит.docx` — основной клиентский формат
- JSON `deliverables/<domain>_технический_аудит.json` — машиночитаемый источник
- Markdown `deliverables/<domain>_технический_аудит.md` — для diff и CI
- Статусы по каждому пункту чеклиста: `ok` | `warning` | `critical`

DOCX генерируется скриптом из JSON:

```bash
python3 .cursor/skills/technical-seo-audit-pipeline/scripts/generate-docx.py \
  --input deliverables/<domain>_технический_аудит.json
```

Чеклист: см. [references/checklist.md](references/checklist.md).

## Вход оркестратора

Перед первым шагом собери у пользователя (или из команды):
- `site_url` — канонический URL сайта (например `https://phsv-apteka.ru/`)
- `site_name` — название компании/бренда (опционально)
- `sample_urls` — 3–5 типовых URL для глубокой проверки (главная, категория, товар/статья, 404)
- `crawl_depth` — `light` (только sample_urls) или `sitemap` (парсинг sitemap, лимит 500 URL)

Стартовый JSON:

```json
{
  "site_url": "https://example.com/",
  "site_name": "Example",
  "sample_urls": [],
  "crawl_depth": "light",
  "lang": "ru"
}
```

## Обязательный вызов субагентов через Task

Каждый шаг — **ТОЛЬКО** через инструмент Task.
- `subagent_type` = точное значение `name` из таблицы ниже
- **ЗАПРЕЩЕНО** использовать `generalPurpose` для замены ролей
- `prompt` — только входные данные шага (JSON + контекст), **не** копировать инструкцию из `.md` субагента
- Шаги 1–5 можно запускать **параллельно** одним сообщением (разные Task)
- Шаг 6 — только после получения JSON от шагов 1–5

| Шаг | Файл | name | Назначение |
|-----|------|------|------------|
| 1 | `seo-redirect-mirror-auditor.md` | seo-redirect-mirror-auditor | Зеркало, www/https, slash, index.php, 404-коды, ЧПУ |
| 2 | `seo-robots-sitemap-auditor.md` | seo-robots-sitemap-auditor | robots.txt, sitemap.xml, crawl policy, мусорные URL |
| 3 | `seo-onpage-meta-auditor.md` | seo-onpage-meta-auditor | Title, Description, H1 — дубли, пустые, множественные |
| 4 | `seo-duplicates-links-auditor.md` | seo-duplicates-links-auditor | Битые ссылки, физические дубли, внутренние редиректы |
| 5 | `seo-ux-schema-auditor.md` | seo-ux-schema-auditor | Скорость, mobile, schema, favicon, breadcrumbs, 302 |
| 6 | `seo-report-assembler.md` | seo-report-assembler | Сборка финального отчёта |

## Схемы handoff

### Старт → шаги 1–5

Передай каждому субагенту:

```json
{
  "site_url": "...",
  "site_name": "...",
  "sample_urls": ["...", "..."],
  "crawl_depth": "light|sitemap",
  "lang": "ru"
}
```

### Шаг 1 → шаг 6

```json
{
  "section": "redirect_mirror",
  "checks": [
    {
      "id": "main_mirror",
      "title": "Анализ корректной настройки главного зеркала сайта",
      "status": "ok|warning|critical",
      "finding": "текст для отчёта",
      "evidence": ["curl -I ...", "URL ..."]
    }
  ],
  "summary": { "critical": 0, "warning": 0, "ok": 0 }
}
```

### Шаг 2 → шаг 6

```json
{
  "section": "robots_sitemap",
  "checks": [ "...same shape..." ],
  "garbage_urls_sample": ["..."],
  "summary": { "critical": 0, "warning": 0, "ok": 0 }
}
```

### Шаг 3 → шаг 6

```json
{
  "section": "onpage_meta",
  "checks": [ "...same shape..." ],
  "metrics": {
    "duplicate_title_count": 0,
    "duplicate_description_count": 0,
    "duplicate_h1_count": 0,
    "multiple_h1_pages_count": 0,
    "missing_h1_pages_count": 0
  },
  "samples": {
    "duplicate_titles": [{"url": "...", "title": "..."}],
    "multiple_h1": [{"url": "...", "h1_count": 2}]
  },
  "summary": { "critical": 0, "warning": 0, "ok": 0 }
}
```

### Шаг 4 → шаг 6

```json
{
  "section": "duplicates_links",
  "checks": [ "...same shape..." ],
  "broken_links": [{"source_url": "...", "target_url": "...", "status": 404}],
  "physical_duplicates": [{"url_a": "...", "url_b": "...", "reason": "..."}],
  "summary": { "critical": 0, "warning": 0, "ok": 0 }
}
```

### Шаг 5 → шаг 6

```json
{
  "section": "ux_schema",
  "checks": [ "...same shape..." ],
  "manual_checks": [
    {"id": "yandex_sanctions", "note": "Требует ручной проверки в Яндекс.Вебмастер"}
  ],
  "summary": { "critical": 0, "warning": 0, "ok": 0 }
}
```

### Шаг 6 — вход

```json
{
  "site_url": "...",
  "site_name": "...",
  "audit_date": "YYYY-MM-DD",
  "sections": {
    "redirect_mirror": { "...": "..." },
    "robots_sitemap": { "...": "..." },
    "onpage_meta": { "...": "..." },
    "duplicates_links": { "...": "..." },
    "ux_schema": { "...": "..." }
  }
}
```

### Шаг 6 — выход

```json
{
  "report_markdown_path": "deliverables/example_com_технический_аудит.md",
  "report_json_path": "deliverables/example_com_технический_аудит.json",
  "report_docx_path": "deliverables/example_com_технический_аудит.docx",
  "totals": { "critical": 0, "warning": 0, "ok": 0 },
  "top_priorities": ["...", "..."]
}
```

## Зоны ответственности оркестратора

**Оркестратор делает сам:**
- Уточняет `site_url` и sample URLs у пользователя
- Запускает Task для шагов 1–5 (параллельно где возможно)
- Валидирует, что каждый ответ — валидный JSON handoff
- Запускает шаг 6 с объединёнными данными
- Показывает пользователю краткую сводку + пути к файлам

**Оркестратор НЕ делает:**
- Не выполняет проверки сам вместо субагентов
- Не использует `generalPurpose` вместо именованных ролей
- Не публикует отчёт как готовое ТЗ для разработчиков без disclaimer

## Инструменты

- `curl`, `Shell` — HTTP-заголовки, редиректы
- `Grep` / `Glob` — если аудит локального проекта в workspace
- Browser MCP — опционально для mobile/schema/speed
- IndexLift (если установлен): `@indexlift-seo-auditor` для углублённого single-page слоя

## Disclaimer для отчёта

В каждый отчёт включай:
> Данный отчёт содержит перечень обнаруженных ошибок и не является готовым техническим заданием для конечных исполнителей.
