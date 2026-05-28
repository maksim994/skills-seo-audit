# Cloud Agents

## Cursor Cloud specific instructions

- Default audit command: `/seo-audit <canonical-site-url>`
- Orchestrator skill: `technical-seo-audit-pipeline` in `.cursor/skills/`
- Reports are written to `deliverables/<domain>_технический_аудит.{json,md}`
- Generate DOCX: `python3 .cursor/skills/technical-seo-audit-pipeline/scripts/generate-docx.py --input deliverables/<file>.json`
- Run subagents via Task with `subagent_type` from `.cursor/agents/` (do not use `generalPurpose`)

## Example prompt

```
/seo-audit https://example.com/
crawl_depth: light
lang: ru
```
