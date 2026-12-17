"""Reproducible stdlib verifier for the Chilean GEO & SEO open datasets (n=104 / 100 unique domains).

Reads the two original public-observation CSVs in `datasets/`, recomputes every
headline metric, validates the 4 overlapping domains across cohorts, optionally
regenerates the strictly anonymized derivative (`datasets/geo_chile_2026_anonymized.csv`),
and verifies zero identifier leakage in the anonymized dataset.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATASETS_DIR = ROOT_DIR / "datasets"
NATIONAL_CSV = DATASETS_DIR / "radiografia-geo-seo-chile-2026.csv"
REGIONAL_CSV = DATASETS_DIR / "radiografia-digital-sur-de-chile-2026.csv"
ANONYMIZED_CSV = DATASETS_DIR / "geo_chile_2026_anonymized.csv"

EXPECTED_OVERLAPS = [
    {"domain": "sanatorioaleman.cl", "regional_line": 2, "national_line": 20},
    {"domain": "clinicaalemanatemuco.cl", "regional_line": 11, "national_line": 19},
    {"domain": "clinicaalemanavaldivia.cl", "regional_line": 21, "national_line": 18},
    {"domain": "clinicaalemanaosorno.cl", "regional_line": 31, "national_line": 37},
]

ANON_FIELDS = [
    "obs_id",
    "entity_id",
    "study_cohort",
    "audit_date",
    "sector_group",
    "region_macrozona",
    "ttfb_ms",
    "has_robots_txt",
    "has_sitemap_robots",
    "explicit_ai_rules",
    "gptbot_rule",
    "oai_searchbot_rule",
    "perplexitybot_rule",
    "claudebot_rule",
    "google_extended_rule",
    "has_llms_txt",
    "llms_status",
    "has_json_ld",
    "json_ld_count",
    "h1_count",
    "has_canonical",
    "title_length",
    "cms_platform",
    "geo_seo_score",
]


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as fh:
        raw = fh.read()
    if raw.startswith("\ufeff"):
        raise AssertionError(f"Unexpected UTF-8 BOM in {path}")
    return list(csv.DictReader(raw.splitlines()))


def build_anonymized_rows(
    nat_rows: list[dict[str, str]], sur_rows: list[dict[str, str]]
) -> list[dict[str, str]]:
    """Produce strictly de-identified rows with opaque sequential entity IDs."""
    domain_to_id: dict[str, str] = {}
    for row in nat_rows + sur_rows:
        dom = row["dominio"].strip().lower()
        if dom not in domain_to_id:
            domain_to_id[dom] = f"ENT-{len(domain_to_id) + 1:03d}"

    out: list[dict[str, str]] = []
    obs_idx = 0

    for row in nat_rows:
        obs_idx += 1
        j_cnt = int(row["jsonld_count"])
        out.append(
            {
                "obs_id": f"OBS-{obs_idx:03d}",
                "entity_id": domain_to_id[row["dominio"].strip().lower()],
                "study_cohort": "nacional",
                "audit_date": "2026-11-21",
                "sector_group": row["sector"].strip(),
                "region_macrozona": "Nacional",
                "ttfb_ms": row["ttfb_ms"].strip(),
                "has_robots_txt": row["has_robots_txt"].strip().lower(),
                "has_sitemap_robots": row["has_sitemap_robots"].strip().lower(),
                "explicit_ai_rules": "unknown",
                "gptbot_rule": row["gptbot"].strip(),
                "oai_searchbot_rule": row["oai_searchbot"].strip(),
                "perplexitybot_rule": row["perplexitybot"].strip(),
                "claudebot_rule": row["claudebot"].strip(),
                "google_extended_rule": row["google_extended"].strip(),
                "has_llms_txt": row["has_llms_txt"].strip().lower(),
                "llms_status": row["llms_status"].strip(),
                "has_json_ld": "true" if j_cnt > 0 else "false",
                "json_ld_count": str(j_cnt),
                "h1_count": row["h1_count"].strip(),
                "has_canonical": row["has_canonical"].strip().lower(),
                "title_length": row["title_len"].strip(),
                "cms_platform": "not_measured",
                "geo_seo_score": row["score_geo_seo"].strip(),
            }
        )

    for row in sur_rows:
        obs_idx += 1
        has_robots = "true" if row["robots_txt_status"].strip() == "Publicado" else "false"
        has_explicit = "true" if row["explicit_ai_rules"].strip() else "false"
        out.append(
            {
                "obs_id": f"OBS-{obs_idx:03d}",
                "entity_id": domain_to_id[row["dominio"].strip().lower()],
                "study_cohort": "sur_de_chile",
                "audit_date": "2026-11-29",
                "sector_group": row["rubro"].strip(),
                "region_macrozona": row["region"].strip(),
                "ttfb_ms": row["ttfb_ms"].strip(),
                "has_robots_txt": has_robots,
                "has_sitemap_robots": row["has_sitemap_robots"].strip().lower(),
                "explicit_ai_rules": has_explicit,
                "gptbot_rule": row["gptbot"].strip(),
                "oai_searchbot_rule": row["oai_searchbot"].strip(),
                "perplexitybot_rule": row["perplexitybot"].strip(),
                "claudebot_rule": row["claudebot"].strip(),
                "google_extended_rule": row["google_extended"].strip(),
                "has_llms_txt": row["has_llms_txt"].strip().lower(),
                "llms_status": row["llms_status"].strip(),
                "has_json_ld": row["has_json_ld"].strip().lower(),
                "json_ld_count": row["json_ld_count"].strip(),
                "h1_count": row["h1_count"].strip(),
                "has_canonical": row["has_canonical"].strip().lower(),
                "title_length": row["title_length"].strip(),
                "cms_platform": row["platform"].strip(),
                "geo_seo_score": "not_scored",
            }
        )

    return out


def write_anonymized_csv(rows: list[dict[str, str]], dest: Path) -> None:
    with dest.open("w", encoding="utf-8", newline="\n") as fh:
        writer = csv.DictWriter(fh, fieldnames=ANON_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def verify_anonymized_csv(
    anon_path: Path, nat_rows: list[dict[str, str]], sur_rows: list[dict[str, str]]
) -> dict[str, int]:
    if not anon_path.exists():
        raise AssertionError(f"Missing anonymized CSV: {anon_path}")
    anon_rows = load_csv(anon_path)
    if len(anon_rows) != 104:
        raise AssertionError(f"Expected 104 anonymized rows, got {len(anon_rows)}")

    forbidden_tokens: set[str] = set()
    for row in nat_rows + sur_rows:
        dom = row["dominio"].strip().lower()
        emp = row["empresa"].strip().lower()
        forbidden_tokens.add(dom)
        if len(emp) >= 4:
            forbidden_tokens.add(emp)

    for idx, row in enumerate(anon_rows, start=2):
        if set(row.keys()) != set(ANON_FIELDS):
            raise AssertionError(f"Unexpected columns at anonymized line {idx}")
        joined = " | ".join(row.values()).lower()
        if "http://" in joined or "https://" in joined or ".cl" in joined or ".com" in joined:
            raise AssertionError(f"Potential URL/domain leak in anonymized line {idx}: {joined}")
        for tok in forbidden_tokens:
            if tok in joined:
                raise AssertionError(f"Identifier leak ({tok}) in anonymized line {idx}")

    unique_entities = len({r["entity_id"] for r in anon_rows})
    if unique_entities != 100:
        raise AssertionError(f"Expected 100 unique entity_id values, got {unique_entities}")
    return {"anonymized_rows": len(anon_rows), "anonymized_unique_entities": unique_entities}


def recompute_and_verify(write_anon: bool = False) -> dict:
    nat_rows = load_csv(NATIONAL_CSV)
    sur_rows = load_csv(REGIONAL_CSV)

    if len(nat_rows) != 50:
        raise AssertionError(f"Expected 50 national rows, got {len(nat_rows)}")
    if len(sur_rows) != 54:
        raise AssertionError(f"Expected 54 regional rows, got {len(sur_rows)}")

    nat_by_dom = {r["dominio"].strip().lower(): (i + 2, r) for i, r in enumerate(nat_rows)}
    sur_by_dom = {r["dominio"].strip().lower(): (i + 2, r) for i, r in enumerate(sur_rows)}

    overlaps = []
    for dom in sorted(set(nat_by_dom) & set(sur_by_dom)):
        overlaps.append(
            {
                "domain": dom,
                "regional_line": sur_by_dom[dom][0],
                "national_line": nat_by_dom[dom][0],
            }
        )

    overlaps_sorted = sorted(overlaps, key=lambda x: x["regional_line"])
    if overlaps_sorted != EXPECTED_OVERLAPS:
        raise AssertionError(f"Overlap mismatch: got {overlaps_sorted}, expected {EXPECTED_OVERLAPS}")

    unique_domains = len(set(nat_by_dom) | set(sur_by_dom))
    total_observations = len(nat_rows) + len(sur_rows)
    if unique_domains != 100 or total_observations != 104:
        raise AssertionError(f"Expected 100 unique / 104 obs, got {unique_domains} / {total_observations}")

    nat_llms = sum(1 for r in nat_rows if r["has_llms_txt"].strip() == "True")
    nat_llms_misconf = sum(1 for r in nat_rows if "Mal configurado" in r["llms_status"])
    nat_jsonld = sum(1 for r in nat_rows if int(r["jsonld_count"]) > 0)
    nat_single_h1 = sum(1 for r in nat_rows if int(r["h1_count"]) == 1)
    nat_gptbot_blocked = sum(1 for r in nat_rows if r["gptbot"].strip() == "Bloqueado")
    nat_oai_blocked = sum(1 for r in nat_rows if r["oai_searchbot"].strip() == "Bloqueado")
    nat_avg_score = round(statistics.mean(int(r["score_geo_seo"]) for r in nat_rows), 1)

    sur_llms = sum(1 for r in sur_rows if r["has_llms_txt"].strip() == "true")
    sur_wp = sum(1 for r in sur_rows if "wordpress" in r["platform"].lower())
    sur_elementor = sum(1 for r in sur_rows if "elementor" in r["platform"].lower())
    sur_no_jsonld = sum(1 for r in sur_rows if r["has_json_ld"].strip() == "false")
    sur_blocks_ai = sum(1 for r in sur_rows if r["blocks_any_ai_bot"].strip() == "true")

    sur_ttfb_all = [int(r["ttfb_ms"]) for r in sur_rows]
    sur_ttfb_median = statistics.median(sur_ttfb_all)
    city_medians = {}
    for city in sorted({r["ciudad"].strip() for r in sur_rows}):
        vals = [int(r["ttfb_ms"]) for r in sur_rows if r["ciudad"].strip() == city]
        city_medians[city] = statistics.median(vals)

    # Hard assertions required by specification
    assert nat_llms == 25, f"Expected 25/50 llms.txt, got {nat_llms}"
    assert sur_llms == 13, f"Expected 13/54 llms.txt, got {sur_llms}"
    assert sur_wp == 31, f"Expected 31/54 WordPress, got {sur_wp}"
    assert sur_elementor == 17, f"Expected 17/54 Elementor, got {sur_elementor}"
    assert sur_ttfb_median == 942.5, f"Expected 942.5 ms regional median TTFB, got {sur_ttfb_median}"
    assert city_medians["Valdivia"] == 548, f"Expected 548 ms Valdivia median, got {city_medians['Valdivia']}"
    assert city_medians["Puerto Montt / Los Lagos"] == 2125, (
        f"Expected 2125 ms Puerto Montt median, got {city_medians['Puerto Montt / Los Lagos']}"
    )

    if write_anon:
        anon_rows = build_anonymized_rows(nat_rows, sur_rows)
        write_anonymized_csv(anon_rows, ANONYMIZED_CSV)

    anon_stats = verify_anonymized_csv(ANONYMIZED_CSV, nat_rows, sur_rows)

    return {
        "ok": True,
        "studies": 2,
        "observations": total_observations,
        "unique_domains": unique_domains,
        "overlaps": overlaps_sorted,
        "national": {
            "n": len(nat_rows),
            "avg_score": nat_avg_score,
            "llms_txt_valid": f"{nat_llms}/{len(nat_rows)}",
            "llms_txt_misconfigured": nat_llms_misconf,
            "json_ld_present": f"{nat_jsonld}/{len(nat_rows)}",
            "single_h1": f"{nat_single_h1}/{len(nat_rows)}",
            "gptbot_blocked": f"{nat_gptbot_blocked}/{len(nat_rows)}",
            "oai_searchbot_blocked": f"{nat_oai_blocked}/{len(nat_rows)}",
        },
        "regional": {
            "n": len(sur_rows),
            "llms_txt_valid": f"{sur_llms}/{len(sur_rows)}",
            "wordpress": f"{sur_wp}/{len(sur_rows)}",
            "elementor": f"{sur_elementor}/{len(sur_rows)}",
            "no_json_ld": f"{sur_no_jsonld}/{len(sur_rows)}",
            "blocks_any_ai_bot": f"{sur_blocks_ai}/{len(sur_rows)}",
            "ttfb_median_ms": sur_ttfb_median,
            "city_ttfb_medians_ms": city_medians,
        },
        "anonymized": anon_stats,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Recompute and assert Chilean GEO/SEO open dataset metrics.")
    ap.add_argument(
        "--write-anonymized",
        action="store_true",
        help="Regenerate datasets/geo_chile_2026_anonymized.csv from the raw CSVs before validating.",
    )
    ap.add_argument("--json", action="store_true", help="Output metrics as JSON.")
    args = ap.parse_args()

    summary = recompute_and_verify(write_anon=args.write_anonymized)
    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print(
            f"VERIFICADO OK | {summary['studies']} estudios | "
            f"{summary['observations']} observaciones / {summary['unique_domains']} dominios únicos | "
            f"4 superpuestos: "
            + ", ".join(f"{o['regional_line']}<->{o['national_line']} ({o['domain']})" for o in summary["overlaps"])
        )
        print(
            f"Nacional (n=50): score={summary['national']['avg_score']}, "
            f"llms.txt={summary['national']['llms_txt_valid']}, "
            f"JSON-LD={summary['national']['json_ld_present']}, "
            f"single_h1={summary['national']['single_h1']}"
        )
        print(
            f"Regional (n=54): llms.txt={summary['regional']['llms_txt_valid']}, "
            f"WP={summary['regional']['wordpress']}, Elementor={summary['regional']['elementor']}, "
            f"TTFB mediana={summary['regional']['ttfb_median_ms']} ms "
            f"(Valdivia={summary['regional']['city_ttfb_medians_ms']['Valdivia']} ms, "
            f"Puerto Montt={summary['regional']['city_ttfb_medians_ms']['Puerto Montt / Los Lagos']} ms)"
        )
        print(
            f"Anonimizado: {summary['anonymized']['anonymized_rows']} filas, "
            f"{summary['anonymized']['anonymized_unique_entities']} entidades únicas, 0 fugas."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
