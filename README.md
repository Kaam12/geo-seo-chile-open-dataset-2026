# Radiografía GEO, SEO Técnico & `llms.txt` en Chile 2026 (`CC BY 4.0`) — Open Dataset (`104` Observaciones / `100` Dominios Únicos)

Paquete abierto de datos empíricos (**2 estudios independientes: `104` observaciones sobre `100` dominios únicos** en Chile, noviembre de 2026), plantillas de **`llms.txt`**, reglas **`robots.txt` para bots de IA (RFC 9309)**, especificación **`text/markdown` / MCP (`https://sustentaweb.cl/api/mcp`)** y scripts reproducibles **100% Python stdlib** (cero dependencias externas).

- **Repositorio Open Data Canónico en GitHub:** [`https://github.com/Kaam12/geo-seo-chile-open-dataset-2026`](https://github.com/Kaam12/geo-seo-chile-open-dataset-2026) *(contiene en línea el dataset nacional `n=50`, `LICENSE` CC BY 4.0, `CITATION.cff` y validador RFC 9309 stdlib; este paquete local consolida además el estudio regional `n=54`, la versión anonimizada y `recompute_metrics.py`)*.
- **Repositorio Complementario de Plantillas (`llms.txt` / `robots.txt`):** [`https://github.com/kaam321-lang/geo-llms-txt-kit-chile`](https://github.com/kaam321-lang/geo-llms-txt-kit-chile)
- **Índice Open Data JSON (`n=104` / `100` dominios únicos):** [https://sustentaweb.cl/datasets/index.json](https://sustentaweb.cl/datasets/index.json)
- **Analizador Web de Bots IA (`robots.txt` + `llms.txt`):** [https://sustentaweb.cl/herramientas/generador-llms-txt-geo/#validador-ia](https://sustentaweb.cl/herramientas/generador-llms-txt-geo/#validador-ia) *(actualmente operando en **modo offline** pegando `robots.txt` en navegador y autodiagnóstico local mientras las consultas remotas externas permanecen desactivadas en mantenimiento con `REMOTE_FETCH_ENABLED = false`)*.

---

## 1. Datasets Empíricos Abiertos (`2` Estudios Independientes · `104` Observaciones / `100` Dominios Únicos)

| Archivo en `datasets/` | Tipo y Alcance | Filas | Dominios | Hallazgos Verificables con `scripts/recompute_metrics.py` |
| :--- | :--- | :---: | :---: | :--- |
| [`datasets/radiografia-geo-seo-chile-2026.csv`](datasets/radiografia-geo-seo-chile-2026.csv) | Observación pública nacional (`2026-11-21`, `27` E-commerce + `23` Clínicas de `60` sondeadas) | `50` | `50` | Score promedio **`73,8/100`** · **`25/50` (`50,0%`)** `/llms.txt` válido (`2/50` mal configurado con `robots.txt`) · **`35/50` (`70,0%`)** JSON-LD · **`24/50` (`48,0%`)** único `<h1>` · **`8/50` (`16,0%`)** bloquea `GPTBot` vs. **`1/50` (`2,0%`)** `OAI-SearchBot`. |
| [`datasets/radiografia-digital-sur-de-chile-2026.csv`](datasets/radiografia-digital-sur-de-chile-2026.csv) | Observación pública Sur de Chile (`2026-11-29`, `62` sondeadas en Concepción, Temuco, Valdivia, Puerto Montt/Los Lagos y Chillán) | `54` | `54` | **`13/54` (`24,1%`)** `/llms.txt` válido · **`31/54` (`57,4%`)** WordPress (**`17/54` = `31,5%`** Elementor, `3/54` Divi) · **`18/54` (`33,3%`)** sin JSON-LD · **`3/54` (`5,6%`)** bloquea bots IA · TTFB mediano **`942,5 ms`** (`548 ms` Valdivia a `2.125 ms` Puerto Montt / Los Lagos). |
| [`datasets/geo_chile_2026_anonymized.csv`](datasets/geo_chile_2026_anonymized.csv) | **Derivado estrictamente anonimizado** (sin nombres de empresas, dominios ni URLs identificables) | `104` | `100` IDs opacos (`ENT-001`..`ENT-100`) | Conserva métricas técnicas, banderas de bots IA, `llms.txt`, JSON-LD, CMS y `TTFB` para redistribución minimizada sin identificadores de terceros. |

### Nota Metodológica de Superposición (`4` Dominios Compartidos)
- Los `2` estudios independientes suman **`104` observaciones sobre `100` dominios únicos**.
- Exactamente **`4` entidades de salud** fueron medidas en ambas fechas bajo cohortes separadas (filas `sur_csv <-> nat_csv` 1-indexadas con cabecera):
  1. `sanatorioaleman.cl`: fila `2` (regional) `<->` fila `20` (nacional)
  2. `clinicaalemanatemuco.cl`: fila `11` (regional) `<->` fila `19` (nacional)
  3. `clinicaalemanavaldivia.cl`: fila `21` (regional) `<->` fila `18` (nacional)
  4. `clinicaalemanaosorno.cl`: fila `31` (regional) `<->` fila `37` (nacional)
- Los porcentajes se mantienen separados por cohorte (`n=50` y `n=54`); las diferencias territoriales de TTFB (`548 ms` Valdivia vs. `2.125 ms` Puerto Montt / Los Lagos) describen mediciones observacionales sin inferir causalidad directa aislada de CMS, hosting o CDN.

- **Estudios interactivos:** [Radiografía GEO & SEO Nacional (`n=50`)](https://sustentaweb.cl/estudios/radiografia-geo-seo-chile-2026/) · [Estudio Digital Sur de Chile (`n=54`)](https://sustentaweb.cl/estudios/radiografia-digital-sur-de-chile-2026/)
- **Metadatos científicos:** [`LICENSE`](LICENSE) · [`CITATION.cff`](CITATION.cff) · [`zenodo_metadata.json`](zenodo_metadata.json) · [`huggingface_dataset_card.md`](huggingface_dataset_card.md)

---

## 2. Derechos de Autor, Licencia CC BY 4.0 vs. Observación Pública

- La licencia **[Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE)** cubre las compilaciones originales, esquemas analíticos, métricas derivadas, plantillas, documentación y scripts Python creados por **Sustenta Web SpA**.
- En los CSV originales de observación pública (`radiografia-geo-seo-chile-2026.csv` y `radiografia-digital-sur-de-chile-2026.csv`), los nombres comerciales, dominios y URLs de terceros corresponden a observaciones empíricas puntuales sobre infraestructura pública web y pertenecen a sus respectivos titulares (su inclusión no implica afiliación ni cesión de marcas).
- Para usos que requieran ausencia total de identificadores comerciales o dominios, utiliza exclusivamente [`datasets/geo_chile_2026_anonymized.csv`](datasets/geo_chile_2026_anonymized.csv).

---

## 3. Reproducibilidad y Scripts Python Stdlib (0 Dependencias Externas)

Requiere **Python 3.10+** (solo biblioteca estándar; **sin `httpx` ni paquetes `pip`**):

### A) Recalcular y verificar todas las métricas desde los CSV originales
```bash
python scripts/recompute_metrics.py --json
# Opcional: regenerar datasets/geo_chile_2026_anonymized.csv y validar 0 fugas
python scripts/recompute_metrics.py --write-anonymized
```

### B) Auditor RFC 9309 de bots IA y `/llms.txt` (`scripts/check_geo_bots.py`)
Alineado regla a regla con `cloudflare/aiBotsCheck.mjs` (`parseRobotsGroups`, `evaluateBot` con desempate `Allow` por mayor longitud de prefijo, `inspectTextDoc` para `/llms.txt` no-HTML >= 40 caracteres, redirecciones manuales acotadas `MAX_REDIRECTS = 3` y validación de IP pública por salto):

```bash
# Modo 100% offline sobre archivos locales (0 conexiones de red)
python scripts/check_geo_bots.py --robots-file templates/robots-ai-2026.txt --llms-file templates/llms-pyme-chile.txt

# Auditoría CLI directa desde terminal (stdlib urllib, 0 httpx)
python scripts/check_geo_bots.py sustentaweb.cl --json
```

---

## 4. Servidor MCP Público (`https://sustentaweb.cl/api/mcp`) y Capa Agéntica

Sustenta Web expone un servidor **Model Context Protocol (MCP)** stateless sobre Streamable HTTP (JSON-RPC 2.0) en `https://sustentaweb.cl/api/mcp`:

1. `check_ai_bots` (`domain`): en el Worker público opera bajo `REMOTE_FETCH_ENABLED = false` para dominios externos (devuelve `HTTP 503` con guía al modo offline), manteniendo activo el autodiagnóstico seguro sobre `sustentaweb.cl` vía `env.ASSETS`.
2. `get_chile_geo_benchmark` (`segment`: `"all" | "nacional" | "sur"`): devuelve métricas verificadas de las `104` observaciones / `100` dominios únicos y enlaces a los CSV CC BY 4.0.
3. `get_sustentaweb_facts` (`topic`: `"overview" | "pricing" | "services" | "contact" | "studies"`): entrega hechos verificables desde `/brand-facts.json`.

- **Discovery Manifests:** [OpenAPI 3.1](https://sustentaweb.cl/openapi.json) · [MCP Card](https://sustentaweb.cl/.well-known/mcp.json) · [A2A Agent Card](https://sustentaweb.cl/.well-known/agent-card.json) · [AI Plugin](https://sustentaweb.cl/.well-known/ai-plugin.json)
- **Negociación Markdown (`text/markdown`):** `curl -s -H "Accept: text/markdown" https://sustentaweb.cl/geo-aeo-chile/` o extensión directa `.md` (`X-Robots-Tag: noindex, follow`).

---

## 5. Plantillas Incluidas (`templates/`)

- `templates/llms-pyme-chile.txt` — Plantilla `llms.txt` para pymes B2B/B2C en Chile.
- `templates/llms-clinica-chile.txt` — Plantilla `llms.txt` para clínicas médicas y centros dentales en Chile.
- `templates/llms-ecommerce-chile.txt` — Plantilla `llms.txt` para e-commerce en Chile.
- `templates/robots-ai-2026.txt` — Configuración `robots.txt` separando búsqueda en vivo (`OAI-SearchBot`, `PerplexityBot`, `ClaudeBot`) de entrenamiento (`CCBot`).

---

Mantenido por **[Sustenta Web SpA](https://sustentaweb.cl/)** — Ingeniería SEO Técnico, [GEO/AEO en Chile](https://sustentaweb.cl/geo-aeo-chile/) y Desarrollo Web Next.js (`contacto@sustentaweb.cl` · Blanco Encalada 684, Temuco · Reuniones con cita previa en Av. Providencia 1208, Of. 1601, Santiago).
