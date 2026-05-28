# /seo-audit — технический SEO-аудит сайта

## Результат

Структурированный технический SEO-отчёт на русском (шаблон phsv-apteka.ru):
- `deliverables/<domain>_технический_аудит.docx` — **основной файл для клиента**
- `deliverables/<domain>_технический_аудит.json`
- `deliverables/<domain>_технический_аудит.md`

## Старт

Выполни навык **technical-seo-audit-pipeline** (см. @technical-seo-audit-pipeline).

Если URL не указан — спроси у пользователя канонический адрес сайта и 3–5 sample URL (главная, категория, товар/статья).

## Делегирование (обязательно)

Каждый шаг аудита — **отдельный** вызов Task с `subagent_type` из таблицы навыка.

**НЕ используй `generalPurpose`** — иначе модели и промпты из карточек субагентов не применятся.

### Порядок

1. **Параллельно** (одним сообщением, 5 Task):
   - `seo-redirect-mirror-auditor`
   - `seo-robots-sitemap-auditor`
   - `seo-onpage-meta-auditor`
   - `seo-duplicates-links-auditor`
   - `seo-ux-schema-auditor`

2. Дождись JSON handoff от каждого шага. Если ответ не JSON — попроси субагент вернуть только JSON по схеме.

3. **Последовательно** — `seo-report-assembler` с объединёнными секциями.

## Параметры по умолчанию

```json
{
  "crawl_depth": "light",
  "lang": "ru"
}
```

Для интернет-магазина с большим каталогом предложи `crawl_depth: "sitemap"` (до 500 URL).

## После завершения

Покажи пользователю:
- totals (critical / warning / ok)
- top 5 приоритетов P0
- пути к файлам отчёта

Предложи открыть полный Markdown или выгрузить xlsx-списки URL (если нужно — отдельная задача).
