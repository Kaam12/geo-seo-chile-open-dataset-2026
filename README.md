# Radiografía GEO y SEO Técnico en Chile 2026 (`CC BY 4.0`) — Open Dataset & RFC 9309 AI Crawler Validator

**Español / English** — Open empirical dataset auditing **50 leading Chilean portals** (`27` E-commerce + `23` Healthcare/Clinics, `23` clean UTF-8 columns, part of a **`n=104`** combined Chilean technical cohort alongside `n=54` regional businesses) across Generative Engine Optimization (GEO), `/llms.txt` adoption, RFC 9309 AI bot rules, JSON-LD structured data, semantic `H1` structure, and Time to First Byte (`TTFB`), paired with a zero-dependency SSRF-hardened Python CLI validator.

- **License:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](./LICENSE) (`$0` USD / open science & AI research)
- **Live Interactive Web Validator:** [https://sustentaweb.cl/herramientas/generador-llms-txt-geo/#validador-ia](https://sustentaweb.cl/herramientas/generador-llms-txt-geo/#validador-ia)
- **Primary National Study (`n=50`):** [https://sustentaweb.cl/estudios/radiografia-geo-seo-chile-2026/](https://sustentaweb.cl/estudios/radiografia-geo-seo-chile-2026/)
- **Regional Southern Chile Study (`n=54`):** [https://sustentaweb.cl/estudios/radiografia-digital-sur-de-chile-2026/](https://sustentaweb.cl/estudios/radiografia-digital-sur-de-chile-2026/)

---

## Key Empirical Findings / Hallazgos Empíricos (`2026`)

### 1. National Portal Cohort (`n=50` — `data/radiografia_geo_chile_2026.csv`)
- **Average GEO/SEO Score:** `73.8 / 100` (range `21–100`)
- **`/llms.txt` Adoption:** `50%` published (`25/50`), `46%` absent (`23/50`), `4%` misconfigured serving `robots.txt` directives (`2/50`)
- **Schema JSON-LD & Semantics:** `70%` implement JSON-LD blocks; `48%` maintain a clean single `<h1>` (`52%` omit or duplicate `<h1>`)
- **AI Crawler Governance:** `16%` block `GPTBot` (`8/50`); live search bots (`OAI-SearchBot`, `PerplexityBot`, `ClaudeBot`) still default to implicit rules on most domains
- **Latency (`ttfb_ms`):** `1089.2 ms` mean (`99 ms` – `4220 ms`)

### 2. Regional Southern Chile Cohort (`n=54` Summary)
- **Territorial coverage:** Concepción, Temuco, Valdivia, Chillán, Osorno, and Puerto Montt
- **Stack & Markup:** `57.4%` WordPress (`31.5%` Elementor), `24.1%` `/llms.txt` published, `33.3%` lacking JSON-LD
- **Regional TTFB spread:** `548 ms` median in faster cohorts up to `2,125 ms` median (`3.9x` slower)

---

## Repository Contents

| Path | Description |
|---|---|
| [`data/radiografia_geo_chile_2026.csv`](./data/radiografia_geo_chile_2026.csv) | Clean UTF-8 (no BOM) dataset: `50` records × `23` fields |
| [`scripts/validate_robots_ai.py`](./scripts/validate_robots_ai.py) | Stdlib Python RFC 9309 validator for `/robots.txt` & `/llms.txt` with public-IP SSRF checks |
| [`CITATION.cff`](./CITATION.cff) | Standard citation metadata (ready for Zenodo DOI archiving) |
| [`LICENSE`](./LICENSE) | CC BY 4.0 attribution terms |

---

## RFC 9309 CLI Validator Usage

Requires Python 3.10+ (zero external packages):

```bash
python scripts/validate_robots_ai.py sustentaweb.cl
```

Evaluates `OAI-SearchBot`, `PerplexityBot`, `ClaudeBot`, `GPTBot`, `Google-Extended`, `Applebot-Extended`, and `CCBot` under RFC 9309 rules plus `/llms.txt` availability (`0–100` score).

---

## Citation / Cómo Citar (APA & BibTeX — Zenodo-Ready)

**APA:**
> Arndt, K. (2026). *Radiografía GEO y SEO Técnico en Chile 2026 — Dataset Abierto & Validador RFC 9309* (`n=50` / cohorte `n=104`) [Data set]. Sustenta Web SpA. https://sustentaweb.cl/estudios/radiografia-geo-seo-chile-2026/

```bibtex
@dataset{arndt_2026_geo_seo_chile,
  author       = {Arndt, Kevin},
  title        = {Radiografía GEO y SEO Técnico en Chile 2026 -- Dataset Abierto y Validador RFC 9309},
  year         = {2026},
  publisher    = {Sustenta Web SpA},
  license      = {CC-BY-4.0},
  url          = {https://sustentaweb.cl/estudios/radiografia-geo-seo-chile-2026/}
}
```

- **Contact:** `kevin@sustentaweb.cl` — [Sustenta Web SpA](https://sustentaweb.cl/)
