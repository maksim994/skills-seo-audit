# Cloud Agents

## Cursor Cloud specific instructions

- Default audit command: `/seo-audit <canonical-site-url>`
- Orchestrator skill: `technical-seo-audit-pipeline` in `.cursor/skills/`
- Reports are written to `deliverables/<domain>_технический_аудит.{json,md}`
- Generate DOCX: `python3 .cursor/skills/technical-seo-audit-pipeline/scripts/generate-docx.py --input deliverables/<file>.json`
- Run subagents via Task with `subagent_type` from `.cursor/agents/` (do not use `generalPurpose`)

### Environment details

- Python 3.12+ and `curl` are pre-installed. The only pip dependency is `python-docx` (installed by the update script from `.cursor/skills/technical-seo-audit-pipeline/scripts/requirements.txt`).
- There is no traditional application server, database, or build step. The "application" is the Cursor agent orchestration defined in `.cursor/agents/` and `.cursor/skills/`.
- The two Python scripts (`generate-docx.py`, `generate-tz-docx.py`) are utility scripts that convert JSON reports to DOCX. Test them with `python3 <script> --input <json> --output <docx>`.
- Lint with `ruff check .cursor/skills/technical-seo-audit-pipeline/scripts/`. There are 2 pre-existing unused-import warnings (F401) in the repo.
- `deliverables/` is the output directory for audit reports (gitignored via `.gitkeep`).

## Example prompt

```
/seo-audit https://example.com/
crawl_depth: light
lang: ru
```
