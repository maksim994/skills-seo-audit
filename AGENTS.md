# Cloud Agents

## Cursor Cloud specific instructions

- Default audit command: `/seo-audit <canonical-site-url>`
- Orchestrator skill: `technical-seo-audit-pipeline` in `.cursor/skills/`
- Reports are written to `deliverables/<domain>_технический_аудит.{json,md}`
- Generate DOCX: `python3 .cursor/skills/technical-seo-audit-pipeline/scripts/generate-docx.py --input deliverables/<file>.json`
- Run subagents via Task with `subagent_type` from `.cursor/agents/` (do not use `generalPurpose`)
- Generate TZ DOCX (developer task spec): `python3 .cursor/skills/technical-seo-audit-pipeline/scripts/generate-tz-docx.py --input <file>.json --output <file>.docx` (note: `--output` is **required** unlike `generate-docx.py`)
- No traditional services to start — the runtime is the Cursor Agent system itself. The only runnable code is two Python DOCX-generation scripts.
- `curl` must be available on PATH (used by subagents for HTTP header/redirect checks against target sites).

## Example prompt

```
/seo-audit https://example.com/
crawl_depth: light
lang: ru
```
