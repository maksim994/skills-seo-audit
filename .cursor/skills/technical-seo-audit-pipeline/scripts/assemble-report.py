#!/usr/bin/env python3
"""Assemble unified SEO audit JSON and Markdown from section handoffs."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SEO_FACTORS: dict[str, str] = {
    "search_sanctions": (
        "Санкции и фильтры поисковых систем ограничивают видимость сайта. "
        "Проверка в Яндекс.Вебмастер и Google Search Console обязательна перед продвижением."
    ),
    "viruses": (
        "Заражение сайта вредоносным кодом приводит к предупреждениям в браузере "
        "и исключению из выдачи. Регулярный мониторинг снижает риск потери трафика."
    ),
    "regional_settings": (
        "Региональность в Яндекс.Вебмастер влияет на локальную выдачу "
        "и релевантность для геозависимых запросов."
    ),
    "main_mirror": (
        "Главное зеркало должно быть единственным каноническим адресом сайта. "
        "Несколько доступных копий размывают ссылочный вес и создают дубли в индексе."
    ),
    "www_redirect": (
        "Версии с www и без www воспринимаются как разные сайты. "
        "301-редирект на одно зеркало консолидирует авторитет домена."
    ),
    "http_https_redirect": (
        "HTTPS — стандарт безопасности и сигнал доверия для поисковиков. "
        "Редирект с HTTP на HTTPS обязателен для корректной индексации."
    ),
    "trailing_slash": (
        "Единообразие URL со слешем или без него предотвращает дублирование страниц "
        "и путаницу при канонизации."
    ),
    "multiple_slashes": (
        "Множественные слеши в пути могут открывать дубли URL. "
        "Сервер должен нормализовать их редиректом 301."
    ),
    "index_redirect": (
        "Страницы index.php и index.html часто дублируют главную или служебные пути. "
        "Они должны редиректить на канонический URL или возвращать 404."
    ),
    "not_found_status": (
        "Несуществующие URL должны отдавать HTTP 404, а не 200 или редирект на главную. "
        "Иначе поисковик индексирует «мусорные» страницы."
    ),
    "not_found_template": (
        "Корректный шаблон 404 помогает пользователю и не создаёт ложных сигналов "
        "релевантности для поисковых систем."
    ),
    "friendly_urls": (
        "ЧПУ улучшают кликабельность в выдаче и помогают поисковикам понимать тематику страницы."
    ),
    "subdomains": (
        "Поддомены могут конкурировать с основным доменом в выдаче. "
        "Важно задать единую стратегию индексации и канонизации."
    ),
    "affiliates": (
        "Партнёрские и аффилиатные копии контента создают дубли. "
        "Их нужно закрывать от индексации или канонизировать на основной сайт."
    ),
    "page_speed": (
        "Скорость загрузки влияет на поведенческие факторы и ранжирование, "
        "особенно на мобильных устройствах."
    ),
    "breadcrumbs": (
        "Хлебные крошки улучшают навигацию и могут отображаться в сниппете. "
        "Разметка BreadcrumbList усиливает понимание структуры сайта."
    ),
    "mobile_viewport": (
        "Мобильная адаптивность обязательна: Google использует mobile-first индексацию."
    ),
    "flash_js_content": (
        "Критичный контент должен быть доступен в исходном HTML без обязательного выполнения JS."
    ),
    "frames_content": (
        "Контент во фреймах и iframe часто плохо индексируется и ухудшает UX."
    ),
    "html_comments": (
        "Избыточные HTML-комментарии увеличивают размер страницы "
        "и могут раскрывать внутреннюю структуру."
    ),
    "hidden_content": (
        "Скрытый текст и ссылки (display:none, мелкий шрифт) могут расцениваться "
        "как манипуляция и привести к санкциям."
    ),
    "schema_markup": (
        "Структурированные данные Schema.org расширяют сниппеты "
        "и помогают поисковикам интерпретировать контент."
    ),
    "redirect_302": (
        "Временные редиректы 302 не передают ссылочный вес при постоянном переезде. "
        "Для SEO-постоянных изменений нужен 301."
    ),
    "robots_txt_presence": (
        "Файл robots.txt управляет обходом сайта краулерами и должен отдавать HTTP 200."
    ),
    "robots_txt_content": (
        "Содержимое robots.txt не должно блокировать важные разделы "
        "и должно закрывать служебные и мусорные URL."
    ),
    "sitemap_presence": (
        "Sitemap.xml помогает поисковикам находить и приоритизировать важные страницы."
    ),
    "sitemap_content": (
        "В sitemap должны быть только канонические продвигаемые URL без 404, 301 и дублей."
    ),
    "external_links_nofollow": (
        "Исходящие ссылки на ненадёжные или рекламные ресурсы "
        "следует помечать rel=nofollow/sponsored при необходимости."
    ),
    "external_links_target_blank": (
        "Внешние ссылки с target=_blank без rel=noopener создают уязвимость tabnabbing "
        "и ухудшают безопасность."
    ),
    "canonical_pagination": (
        "Страницы пагинации должны иметь корректный canonical или закрываться от индексации, "
        "чтобы не дублировать листинг."
    ),
    "wrong_canonical": (
        "Ошибочный canonical перенаправляет вес страницы на другой URL "
        "и может исключить страницу из релевантной выдачи."
    ),
    "broken_links": (
        "Битые внутренние ссылки ухудшают краулинг, UX и доверие поисковых систем."
    ),
    "internal_redirects": (
        "Цепочки редиректов и устаревшие URL в перелинковке замедляют обход "
        "и размывают передачу веса."
    ),
    "physical_duplicates": (
        "Физические дубли — одинаковый контент по разным URL. "
        "Они конкурируют в индексе и снижают релевантность."
    ),
    "duplicate_title": (
        "Уникальный Title — ключевой фактор релевантности. Дубли размывают позиции."
    ),
    "empty_title": (
        "Отсутствие Title лишает страницу основного сигнала тематики в выдаче."
    ),
    "duplicate_description": (
        "Дубли meta description снижают CTR и могут указывать на шаблонные ошибки CMS."
    ),
    "empty_description": (
        "Пустой description не критичен для ранжирования, но ухудшает привлекательность сниппета."
    ),
    "duplicate_h1": (
        "H1 задаёт главную тему страницы. Повторяющиеся заголовки на разных URL создают путаницу."
    ),
    "multiple_h1": (
        "Несколько H1 на странице размывают семантический фокус документа."
    ),
    "missing_h1": (
        "Отсутствие H1 усложняет понимание темы страницы поисковыми системами."
    ),
    "title_h1_mismatch": (
        "Согласованность Title и H1 укрепляет релевантность и улучшает восприятие страницы."
    ),
    "favicon": (
        "Фавикон повышает узнаваемость бренда в закладках и вкладках браузера."
    ),
    "yandex_sitelinks": (
        "Быстрые ссылки в Яндексе формируются автоматически на основе структуры "
        "и популярности разделов."
    ),
    "heading_structure": (
        "Иерархия H2–H6 структурирует контент и помогает поисковикам выделять смысловые блоки."
    ),
    "garbage_urls_indexable": (
        "GET-параметры, служебные пути и пагинация не должны индексироваться как отдельные страницы."
    ),
    "garbage_urls_in_index": (
        "Мусорные URL в индексе размывают краулинговый бюджет и создают дубли в выдаче."
    ),
    "redirects_302_sitemap": (
        "URL с редиректами не должны попадать в sitemap — краулер тратит бюджет впустую."
    ),
    "yandex_business": (
        "Карточка в Яндекс.Бизнесе усиливает локальное присутствие и доверие к бренду."
    ),
    "google_business": (
        "Google Business Profile важен для локального SEO и отображения в картах."
    ),
}

# 48 checklist items: id -> title (order preserved)
CHECKLIST_ORDER: list[tuple[str, str]] = [
    ("search_sanctions", "Санкции поисковых систем"),
    ("viruses", "Вирусы"),
    ("regional_settings", "Региональность"),
    ("main_mirror", "Анализ корректной настройки главного зеркала сайта"),
    ("www_redirect", "Редирект www → без www"),
    ("http_https_redirect", "Редирект http → https"),
    ("trailing_slash", "Trailing slash"),
    ("multiple_slashes", "Множественные слеши"),
    ("index_redirect", "Редирект со страниц index.php / index.html"),
    ("not_found_status", "Код ответа для несуществующих страниц (404)"),
    ("not_found_template", "Шаблон страницы 404"),
    ("friendly_urls", "ЧПУ (человеко-понятные URL)"),
    ("subdomains", "Поддомены"),
    ("affiliates", "Аффилиаты"),
    ("page_speed", "Скорость загрузки"),
    ("breadcrumbs", "Хлебные крошки"),
    ("mobile_viewport", "Мобильная версия / адаптивность"),
    ("flash_js_content", "Контент во Flash/JS"),
    ("frames_content", "Контент во фреймах"),
    ("html_comments", "Лишний закомментированный код"),
    ("hidden_content", "Скрытый контент"),
    ("schema_markup", "Микроразметка Schema.org"),
    ("redirect_302", "302 редиректы"),
    ("robots_txt_presence", "Наличие robots.txt"),
    ("robots_txt_content", "Корректность robots.txt"),
    ("sitemap_presence", "Наличие sitemap.xml"),
    ("sitemap_content", "Корректность sitemap.xml"),
    ("external_links_nofollow", "Внешние исходящие ссылки"),
    ("external_links_target_blank", 'target="_blank" на внешних ссылках'),
    ("canonical_pagination", "Canonical на страницах пагинации"),
    ("wrong_canonical", "Ошибочный canonical"),
    ("broken_links", "Битые ссылки"),
    ("internal_redirects", "Внутренние редиректы"),
    ("physical_duplicates", "Физические дубли страниц"),
    ("duplicate_title", "Дубли Title"),
    ("empty_title", "Пустой Title"),
    ("duplicate_description", "Дубли Description"),
    ("empty_description", "Пустой Description"),
    ("duplicate_h1", "Дубли H1"),
    ("multiple_h1", "Несколько H1 на странице"),
    ("missing_h1", "Отсутствие H1"),
    ("favicon", "Фавикон"),
    ("yandex_sitelinks", "Быстрые ссылки (Яндекс)"),
    ("heading_structure", "H2–H6 для несемантических блоков"),
    ("garbage_urls_indexable", "Мусорные страницы доступны для индексации"),
    ("garbage_urls_in_index", "Мусорные страницы в индексе"),
    ("yandex_business", "Яндекс.Бизнес"),
    ("google_business", "Google Business Profile"),
]

# Extra checks from subagents not in base 48
EXTRA_CHECKS = [
    ("title_h1_mismatch", "Title vs H1"),
    ("redirects_302_sitemap", "302 в sitemap"),
]

STATUS_EMOJI = {"ok": "✅", "warning": "⚠️", "critical": "🔴"}
STATUS_LABEL = {
    "ok": "Все в порядке",
    "warning": "Есть замечания",
    "critical": "Есть проблема",
}


def slug_anchor(title: str, check_id: str) -> str:
    return check_id


def enrich_check(check: dict) -> dict:
    cid = check.get("id", "")
    out = dict(check)
    if "seo_factor" not in out or not out["seo_factor"]:
        out["seo_factor"] = SEO_FACTORS.get(
            cid,
            "Фактор влияет на индексацию, релевантность или доверие поисковых систем к сайту.",
        )
    return out


def collect_checks(sections: dict) -> dict[str, dict]:
    by_id: dict[str, dict] = {}
    for section_key, section in sections.items():
        for check in section.get("checks") or []:
            cid = check.get("id")
            if cid:
                by_id[cid] = enrich_check(check)
        for manual in section.get("manual_checks") or []:
            mid = manual.get("id", "")
            if mid == "yandex_sanctions":
                by_id["search_sanctions"] = enrich_check(
                    {
                        "id": "search_sanctions",
                        "title": "Санкции поисковых систем",
                        "status": "warning",
                        "finding": manual.get(
                            "note",
                            "Требует ручной проверки в Яндекс.Вебмастер и Google Search Console.",
                        ),
                        "evidence": [],
                    }
                )
    return by_id


def build_unified_checks(by_id: dict[str, dict]) -> list[dict]:
    unified: list[dict] = []
    for cid, title in CHECKLIST_ORDER:
        if cid in by_id:
            check = dict(by_id[cid])
            if not check.get("title"):
                check["title"] = title
            unified.append(enrich_check(check))
        else:
            unified.append(
                enrich_check(
                    {
                        "id": cid,
                        "title": title,
                        "status": "warning",
                        "finding": "Не проверялось в автоматическом режиме.",
                        "evidence": [],
                    }
                )
            )
    for cid, title in EXTRA_CHECKS:
        if cid in by_id:
            check = dict(by_id[cid])
            if not check.get("title"):
                check["title"] = title
            unified.append(enrich_check(check))
    return unified


def compute_totals(checks: list[dict]) -> dict[str, int]:
    totals = {"critical": 0, "warning": 0, "ok": 0}
    for c in checks:
        st = c.get("status", "warning")
        if st in totals:
            totals[st] += 1
    return totals


def build_priorities(checks: list[dict]) -> list[str]:
    p0: list[str] = []
    p1: list[str] = []
    p2: list[str] = []

    high_impact_warnings = {
        "sitemap_presence",
        "sitemap_content",
        "robots_txt_content",
        "broken_links",
        "missing_h1",
        "page_speed",
        "favicon",
    }

    for c in checks:
        st = c.get("status")
        title = c.get("title", c.get("id", ""))
        if st == "critical":
            p0.append(f"[P0] {title}: {c.get('finding', '')}")
        elif st == "warning" and c.get("id") in high_impact_warnings:
            p1.append(f"[P1] {title}: {c.get('finding', '')}")
        elif st == "warning" and c.get("finding") == "Не проверялось в автоматическом режиме.":
            p2.append(f"[P2] {title}: выполнить ручную проверку")
        elif st == "warning":
            p2.append(f"[P2] {title}: {c.get('finding', '')}")

    return p0 + p1 + p2


def build_markdown(data: dict) -> str:
    site_url = data["site_url"]
    site_name = data.get("site_name", site_url)
    audit_date = data.get("audit_date", "")
    checks = data["checks"]
    totals = data["totals"]
    priorities = data.get("top_priorities") or []
    metrics = data.get("metrics") or {}
    appendix = data.get("appendix") or {}

    lines: list[str] = []
    lines.append(f"# Технический аудит сайта {site_name}")
    lines.append("")
    lines.append(f"**Сайт:** {site_url}  ")
    lines.append(f"**Дата аудита:** {audit_date}")
    lines.append("")

    lines.append("## Введение")
    lines.append("")
    lines.append(
        "Цель технического аудита — выявить критические ошибки, мешающие корректному "
        "индексированию и продвижению сайта в поисковых системах, и определить способы их устранения."
    )
    lines.append("")
    lines.append(
        "Выполнение рекомендаций с высоким приоритетом (P0) имеет первостепенное значение: "
        "их несоблюдение создаёт серьёзные препятствия для SEO."
    )
    lines.append("")
    lines.append(
        "> Данный отчёт содержит перечень обнаруженных ошибок и **не является** готовым "
        "техническим заданием для конечных исполнителей."
    )
    lines.append("")

    lines.append("## Легенда статусов")
    lines.append("")
    lines.append("- ✅ **ok** — Все в порядке")
    lines.append("- ⚠️ **warning** — Есть замечания (не критично для продвижения)")
    lines.append("- 🔴 **critical** — Есть проблема (первостепенная задача)")
    lines.append("")

    lines.append("## Оглавление")
    lines.append("")
    for i, check in enumerate(checks, 1):
        cid = check.get("id", f"check-{i}")
        title = check.get("title", cid)
        lines.append(f"{i}. [{title}](#{cid})")
    lines.append("")

    lines.append("## Сводка")
    lines.append("")
    lines.append("| Статус | Количество |")
    lines.append("|--------|------------|")
    lines.append(f"| 🔴 critical | {totals.get('critical', 0)} |")
    lines.append(f"| ⚠️ warning | {totals.get('warning', 0)} |")
    lines.append(f"| ✅ ok | {totals.get('ok', 0)} |")
    lines.append("")

    lines.append("## Приоритет исправлений")
    lines.append("")
    for item in priorities:
        lines.append(f"- {item}")
    lines.append("")

    for check in checks:
        cid = check.get("id", "check")
        title = check.get("title", cid)
        status = check.get("status", "warning")
        emoji = STATUS_EMOJI.get(status, "")
        label = STATUS_LABEL.get(status, status)
        lines.append(f"## {title} {{#{cid}}}")
        lines.append("")
        lines.append(f"**Статус:** {emoji} {label}")
        lines.append("")
        lines.append(check.get("finding", ""))
        lines.append("")
        evidence = check.get("evidence") or []
        if evidence:
            lines.append("**Доказательства / примеры:**")
            lines.append("")
            for ev in evidence:
                lines.append(f"- {ev}")
            lines.append("")
        lines.append("**Об этом SEO факторе:**")
        lines.append("")
        lines.append(check.get("seo_factor", ""))
        lines.append("")

    if metrics:
        lines.append("## Метрики on-page")
        lines.append("")
        lines.append("| Метрика | Значение |")
        lines.append("|---------|----------|")
        for key, value in metrics.items():
            lines.append(f"| {key} | {value} |")
        lines.append("")

    lines.append("## Приложение")
    lines.append("")
    sample_sections = [
        ("duplicate_titles", "Дубли Title (примеры)"),
        ("missing_h1", "Страницы без H1 (примеры)"),
        ("broken_links", "Битые ссылки (примеры)"),
        ("physical_duplicates", "Физические дубли (примеры)"),
        ("garbage_urls_sample", "Мусорные URL (примеры)"),
    ]
    for key, heading in sample_sections:
        items = appendix.get(key) or []
        if not items:
            continue
        lines.append(f"### {heading}")
        lines.append("")
        for item in items[:20]:
            if isinstance(item, dict):
                parts = [f"{k}: {v}" for k, v in item.items()]
                lines.append(f"- {', '.join(parts)}")
            else:
                lines.append(f"- {item}")
        if len(items) > 20:
            lines.append(f"- … и ещё {len(items) - 20} записей (см. JSON)")
        lines.append("")
    lines.append("*Полные выборки и evidence — в файле JSON.*")
    lines.append("")

    return "\n".join(lines)


def assemble(input_data: dict) -> dict:
    sections = input_data.get("sections") or {}
    by_id = collect_checks(sections)
    checks = build_unified_checks(by_id)
    totals = compute_totals(checks)

    onpage = sections.get("onpage_meta") or {}
    robots = sections.get("robots_sitemap") or {}
    dupes = sections.get("duplicates_links") or {}

    appendix = {
        "duplicate_titles": (onpage.get("samples") or {}).get("duplicate_titles") or [],
        "missing_h1": (onpage.get("samples") or {}).get("missing_h1") or [],
        "broken_links": dupes.get("broken_links") or [],
        "physical_duplicates": dupes.get("physical_duplicates") or [],
        "garbage_urls_sample": robots.get("garbage_urls_sample") or [],
    }

    report = {
        "site_url": input_data.get("site_url", ""),
        "site_name": input_data.get("site_name", ""),
        "audit_date": input_data.get("audit_date", ""),
        "totals": totals,
        "checks": checks,
        "metrics": onpage.get("metrics") or {},
        "appendix": appendix,
        "top_priorities": [],
    }
    report["top_priorities"] = build_priorities(checks)
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Orchestrator handoff JSON")
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--output-md", required=True)
    args = parser.parse_args()

    with Path(args.input).open(encoding="utf-8") as f:
        input_data = json.load(f)

    report = assemble(input_data)

    out_json = Path(args.output_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    with out_json.open("w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    md = build_markdown(report)
    out_md = Path(args.output_md)
    with out_md.open("w", encoding="utf-8") as f:
        f.write(md)

    print(json.dumps({"totals": report["totals"], "checks_count": len(report["checks"])}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
