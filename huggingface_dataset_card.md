---
license: cc-by-4.0
language:
- es
tags:
- geo
- seo
- llms-txt
- rfc9309
- chile
- ai-crawlers
- schema-org
- core-web-vitals
- ttfb
pretty_name: Radiografía GEO, SEO Técnico y Visibilidad de Bots IA en Chile 2026 (104 Observaciones / 100 Dominios Únicos)
size_categories:
- n<1K
task_categories:
- tabular-classification
configs:
- config_name: nacional
  data_files:
  - split: train
    path: datasets/radiografia-geo-seo-chile-2026.csv
- config_name: sur_de_chile
  data_files:
  - split: train
    path: datasets/radiografia-digital-sur-de-chile-2026.csv
- config_name: anonymized
  data_files:
  - split: train
    path: datasets/geo_chile_2026_anonymized.csv
---

# Radiografía GEO, SEO Técnico y Visibilidad de Bots IA en Chile 2026 (`104` Observaciones / `100` Dominios Únicos)

Conjunto de datos empíricos abiertos recopilados mediante auditoría HTTP en vivo por **[Sustenta Web SpA](https://sustentaweb.cl/)** durante noviembre de 2026 a través de **2 estudios independientes que reúnen `104` observaciones sobre `100` dominios únicos en Chile**.

Evalúa la preparación técnica frente a buscadores tradicionales (Google Search) y motores generativos de IA (**ChatGPT Search / `OAI-SearchBot`**, **Perplexity**, **Claude** y **Google AI Mode / `Google-Extended`**).

## Alcance de Licencia (`CC BY 4.0` vs. Observación Pública) y Versión Anonimizada

- **Licencia [`CC BY 4.0`](LICENSE):** cubre las compilaciones, esquemas derivados, métricas, documentación, plantillas y scripts Python (`scripts/recompute_metrics.py` y `scripts/check_geo_bots.py`) publicados por Sustenta Web SpA.
- **Datos de observación pública:** los CSV originales (`nacional` y `sur_de_chile`) registran mediciones técnicas puntuales sobre sitios web públicos; los nombres comerciales, dominios y URLs pertenecen a sus respectivos titulares y no implican respaldo comercial.
- **Configuración `anonymized` ([`datasets/geo_chile_2026_anonymized.csv`](datasets/geo_chile_2026_anonymized.csv)):** derivado estrictamente desidentificado (`104` filas, `100` IDs opacos `ENT-001`..`ENT-100`) sin nombres de empresas, dominios ni URLs identificables.

## Subconjuntos Incluidos

### 1. `nacional` — `datasets/radiografia-geo-seo-chile-2026.csv` (`n=50`)
- **Muestra:** `50` grandes marcas auditadas (`27` E-commerce + `23` Clínicas y Salud Privada) de `60` dominios sondeados sin bloqueo WAF el `2026-11-21`.
- **Resultados verificables:**
  - Score GEO & SEO promedio: **`73,8 / 100`** (`75,7` Clínicas vs. `72,2` E-commerce).
  - Adopción de `/llms.txt` válido: **`50,0%`** (`25/50`), más **`4,0%`** (`2/50`) mal configurado sirviendo directivas de `robots.txt` dentro de `/llms.txt`.
  - Schema JSON-LD presente en **`70,0%`** (`35/50`); un único `<h1>` limpio en **`48,0%`** (`24/50`).
  - Bloqueo en `robots.txt`: **`16,0%`** (`8/50`) bloquea `GPTBot`, mientras solo **`2,0%`** (`1/50`) restringe `OAI-SearchBot`.

### 2. `sur_de_chile` — `datasets/radiografia-digital-sur-de-chile-2026.csv` (`n=54`)
- **Muestra:** `54` empresas activas de `62` sondeadas (`8` excluidas por timeout, socket error o hosting suspendido) en **Concepción (Biobío)**, **Temuco (La Araucanía)**, **Valdivia (Los Ríos)**, **Puerto Montt / Osorno / Los Lagos** y **Chillán (Ñuble)** el `2026-11-29`.
- **Resultados verificables:**
  - Adopción de `/llms.txt` válido: **`24,1%`** (`13/54`).
  - Stack CMS: **`57,4%`** (`31/54`) WordPress (**`31,5%`** / `17/54` Elementor, **`5,6%`** / `3/54` Divi) frente a **`5,6%`** (`3/54`) Next.js.
  - **`33,3%`** (`18/54`) carece de JSON-LD; **`5,6%`** (`3/54`) bloquea al menos un bot de IA.
  - TTFB mediano global: **`942,5 ms`** (`548 ms` en Valdivia vs. `2.125 ms` en Puerto Montt / Los Lagos; datos observacionales por ciudad sin causalidad aislada de plataforma).

### Superposición Entre Cohortes (`4` Dominios)
Cuatro instituciones de salud aparecen en ambas cohortes independientes: `sanatorioaleman.cl` (filas `2<->20`), `clinicaalemanatemuco.cl` (filas `11<->19`), `clinicaalemanavaldivia.cl` (filas `21<->18`) y `clinicaalemanaosorno.cl` (filas `31<->37`), sumando **`104` observaciones sobre `100` dominios únicos**. Todas las cifras son reproducibles con `python scripts/recompute_metrics.py`.

## Repositorios y Acceso Web

- **Repositorio Open Data Canónico en GitHub:** https://github.com/Kaam12/geo-seo-chile-open-dataset-2026
- **Repositorio Complementario de Plantillas:** https://github.com/kaam321-lang/geo-llms-txt-kit-chile
- **Estudio Nacional (`n=50`):** https://sustentaweb.cl/estudios/radiografia-geo-seo-chile-2026/
- **Estudio Sur de Chile (`n=54`):** https://sustentaweb.cl/estudios/radiografia-digital-sur-de-chile-2026/
- **Índice JSON (`n=104` / `100` dominios únicos):** https://sustentaweb.cl/datasets/index.json
- **MCP Server Público:** `https://sustentaweb.cl/api/mcp`
- **Analizador de Bots IA (modo offline pegando `robots.txt`; consulta remota externa en mantenimiento con `REMOTE_FETCH_ENABLED = false`):** https://sustentaweb.cl/herramientas/generador-llms-txt-geo/#validador-ia

## Citación (BibTeX)

```bibtex
@dataset{arndt2026geochile,
  author       = {Arndt, Kevin and {Sustenta Web SpA}},
  title        = {Radiografía GEO, SEO Técnico y Visibilidad de Bots IA en Chile 2026 (104 Observaciones / 100 Dominios Únicos)},
  year         = {2026},
  publisher    = {Sustenta Web SpA},
  url          = {https://github.com/Kaam12/geo-seo-chile-open-dataset-2026},
  license      = {CC-BY-4.0}
}
```
