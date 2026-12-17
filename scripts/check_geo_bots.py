"""Stdlib-only RFC 9309 AI crawler & /llms.txt validator aligned with cloudflare/aiBotsCheck.mjs.

Zero third-party dependencies (uses Python stdlib urllib/ipaddress/socket only).
Supports both offline file evaluation (--robots-file) and manual bounded-redirect
HTTPS/HTTP inspection with pre-hop public-IP checks.

Security note: Like any unprivileged stdlib urllib client without a custom
socket-level pinned connector, live fetching validates DNS before opening the
connection and therefore cannot independently prevent sub-second OS-level DNS
rebinding TOCTOU; for untrusted multi-tenant web backends, isolate egress at the
network layer (which is why sustentaweb.cl keeps REMOTE_FETCH_ENABLED = false
on its public Worker and runs the interactive tool in offline paste mode).
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

VALIDATOR_UA = (
    "SustentaWeb-GeoValidator/1.0 (+https://sustentaweb.cl/herramientas/generador-llms-txt-geo/)"
)
MAX_BODY_BYTES = 100_000
MAX_REDIRECTS = 3
FETCH_TIMEOUT_S = 6.0

PUBLIC_DOMAIN_RE = re.compile(
    r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+$"
)
IPV4_RE = re.compile(r"^\d{1,3}(?:\.\d{1,3}){3}$")
RESERVED_TLD_RE = re.compile(
    r"\.(?:local|internal|localhost|home\.arpa|invalid|test|example|onion)$", re.I
)
ROOT_MATCH_PATTERNS = {"/", "/$", "/*", "/*$", "*", "*$", "*/", "*/$", "*/*", "*/*$"}

AI_BOTS = [
    {"bot": "OAI-SearchBot", "vendor": "OpenAI", "role": "search"},
    {"bot": "PerplexityBot", "vendor": "Perplexity AI", "role": "search"},
    {"bot": "ClaudeBot", "vendor": "Anthropic", "role": "search"},
    {"bot": "GPTBot", "vendor": "OpenAI", "role": "training"},
    {"bot": "Google-Extended", "vendor": "Google", "role": "training"},
    {"bot": "Applebot-Extended", "vendor": "Apple", "role": "training"},
    {"bot": "CCBot", "vendor": "Common Crawl", "role": "training"},
]


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Disable urllib automatic redirect following so every hop is validated manually."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def normalize_domain(raw: str) -> str:
    without_proto = re.sub(r"^https?://", "", (raw or "").strip(), flags=re.I).lower()
    return re.split(r"[/?#]", without_proto, maxsplit=1)[0].strip().rstrip(".")


def validate_public_domain(domain: str) -> str | None:
    if not domain:
        return "Ingresa un dominio válido (ej: tusitio.cl)."
    if len(domain) > 253:
        return "El dominio supera los 253 caracteres."
    if re.search(r"[:@\[\]]", domain):
        return "Dominio inválido: no incluyas puertos, credenciales ni IPv6."
    if IPV4_RE.match(domain) or re.search(r"\.\d+$", domain):
        return "No se permiten direcciones IP."
    if domain == "localhost" or RESERVED_TLD_RE.search(domain):
        return "No se permiten hosts locales, reservados ni internos."
    return None if PUBLIC_DOMAIN_RE.match(domain) else "Formato de dominio público inválido."


def assert_public_host(hostname: str) -> None:
    infos = socket.getaddrinfo(hostname, None, proto=socket.IPPROTO_TCP)
    if not infos:
        raise ValueError(f"Sin resolución DNS para {hostname}")
    for info in infos:
        raw_ip = info[4][0].split("%", 1)[0]
        ip = ipaddress.ip_address(raw_ip)
        mapped = getattr(ip, "ipv4_mapped", None)
        candidates = [ip, mapped] if mapped is not None else [ip]
        for candidate in candidates:
            if (
                candidate.is_private
                or candidate.is_loopback
                or candidate.is_link_local
                or candidate.is_multicast
                or candidate.is_reserved
                or candidate.is_unspecified
                or not candidate.is_global
            ):
                raise ValueError(f"IP no pública bloqueada para {hostname}: {ip}")


def is_allowed_target_url(raw_url: str) -> tuple[bool, str | None]:
    if not raw_url:
        return False, None
    parsed = urllib.parse.urlparse(raw_url)
    if parsed.scheme not in ("http", "https") or parsed.username or parsed.password:
        return False, None
    if parsed.port not in (None, 80, 443) or not parsed.hostname:
        return False, None
    host = parsed.hostname.lower().rstrip(".")
    if validate_public_domain(host) is not None:
        return False, None
    return True, host


def fetch_target(target_url: str, timeout_s: float = FETCH_TIMEOUT_S) -> dict:
    opener = urllib.request.build_opener(_NoRedirectHandler())
    current_url = target_url
    for hop in range(MAX_REDIRECTS + 1):
        allowed, host = is_allowed_target_url(current_url)
        if not allowed or host is None:
            return {"status": 400, "content_type": "", "text": "", "ssrf_blocked": True}
        try:
            assert_public_host(host)
        except (ValueError, socket.gaierror) as exc:
            return {
                "status": 400,
                "content_type": "",
                "text": "",
                "ssrf_blocked": isinstance(exc, ValueError),
                "error": str(exc),
            }

        req = urllib.request.Request(
            current_url,
            method="GET",
            headers={
                "User-Agent": VALIDATOR_UA,
                "Accept": "text/plain, text/markdown, text/html;q=0.8, */*;q=0.5",
            },
        )
        try:
            with opener.open(req, timeout=timeout_s) as resp:
                raw = resp.read(MAX_BODY_BYTES)
                ctype = (resp.headers.get("Content-Type") or "").lower()
                return {
                    "status": resp.status,
                    "content_type": ctype,
                    "text": raw.decode("utf-8", errors="replace"),
                    "ssrf_blocked": False,
                }
        except urllib.error.HTTPError as exc:
            if 300 <= exc.code < 400:
                loc = exc.headers.get("Location")
                if not loc or hop == MAX_REDIRECTS:
                    return {
                        "status": 0,
                        "content_type": "",
                        "text": "",
                        "ssrf_blocked": False,
                        "error": "Redirección excesiva o vacía",
                    }
                current_url = urllib.parse.urljoin(current_url, loc)
                continue
            raw = exc.read(MAX_BODY_BYTES) if exc.fp else b""
            ctype = (exc.headers.get("Content-Type") or "").lower() if exc.headers else ""
            return {
                "status": exc.code,
                "content_type": ctype,
                "text": raw.decode("utf-8", errors="replace"),
                "ssrf_blocked": False,
            }
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            return {
                "status": 0,
                "content_type": "",
                "text": "",
                "ssrf_blocked": False,
                "error": str(exc),
            }
    return {"status": 0, "content_type": "", "text": "", "ssrf_blocked": False, "error": "Demasiadas redirecciones"}


def inspect_text_doc(res: dict, min_len: int = 0, preview_limit: int = 400) -> dict:
    status = res.get("status", 0) or 0
    trimmed = (res.get("text") or "").lstrip("\ufeff").strip()
    is_html = "text/html" in (res.get("content_type") or "") or bool(
        re.match(r"^<(?:!doctype|html)\b", trimmed, re.I)
    )
    is_clean_200 = status == 200 and not is_html
    found = is_clean_200 and len(trimmed) >= min_len
    doc = {
        "found": found,
        "status": status,
        "length": len(trimmed) if is_clean_200 else 0,
        "preview": trimmed[:preview_limit] if found else "",
        "trimmed": trimmed,
    }
    if res.get("error"):
        doc["error"] = res["error"]
    return doc


def parse_robots_groups(text: str) -> list[dict]:
    """Mirror cloudflare/aiBotsCheck.mjs parseRobotsGroups (RFC 9309 state machine)."""
    groups: list[dict] = []
    agents: list[str] = []
    rules: list[dict[str, str]] = []
    saw_rule = False

    for raw_line in (text or "").lstrip("\ufeff").splitlines():
        hash_idx = raw_line.find("#")
        clean = (raw_line if hash_idx == -1 else raw_line[:hash_idx]).strip()
        colon_idx = clean.find(":")
        if not clean or colon_idx == -1:
            continue
        field = clean[:colon_idx].strip().lower()
        value = clean[colon_idx + 1 :].strip()
        if field == "user-agent":
            if saw_rule and agents:
                groups.append({"agents": agents, "rules": rules})
                agents = []
                rules = []
            saw_rule = False
            if value:
                agents.append(value.lower())
        elif field in ("allow", "disallow") and agents:
            saw_rule = True
            rules.append({"type": field, "pattern": value})
        elif agents and field != "sitemap":
            saw_rule = True

    if agents:
        groups.append({"agents": agents, "rules": rules})
    return groups


def evaluate_bot(bot_meta: dict, groups: list[dict], robots_doc: dict, robots_unreachable: bool) -> dict:
    """Mirror cloudflare/aiBotsCheck.mjs evaluateBot (longest-prefix + Allow tie-breaker)."""
    if robots_unreachable:
        rule_msg = (
            f"robots.txt inaccesible: {robots_doc['error']} (RFC 9309)"
            if robots_doc.get("error")
            else f"robots.txt inaccesible (HTTP {robots_doc['status']}, RFC 9309)"
        )
        return {**bot_meta, "status": "unknown", "matchedAgent": None, "rule": rule_msg}

    if not robots_doc["found"]:
        return {
            **bot_meta,
            "status": "allowed",
            "matchedAgent": None,
            "rule": f"Sin robots.txt (HTTP {robots_doc['status'] or 404} — permitido por defecto RFC 9309)",
        }

    bot_lc = bot_meta["bot"].lower()
    explicit = [g for g in groups if bot_lc in g["agents"]]
    selected = explicit if explicit else [g for g in groups if "*" in g["agents"]]
    matched_agent = bot_meta["bot"] if explicit else ("*" if selected else None)

    if not selected:
        return {**bot_meta, "status": "allowed", "matchedAgent": None, "rule": "Sin bloque coincidente (permitido)"}

    rules = [r for g in selected for r in g["rules"]]
    winner = None
    best_len = -1
    for r in rules:
        pat = r["pattern"]
        if not pat or re.sub(r"\*+", "*", pat) not in ROOT_MATCH_PATTERNS:
            continue
        if len(pat) > best_len or (len(pat) == best_len and r["type"] == "allow"):
            best_len = len(pat)
            winner = r

    if winner is not None:
        label = "Allow" if winner["type"] == "allow" else "Disallow"
        return {
            **bot_meta,
            "status": "allowed" if winner["type"] == "allow" else "blocked",
            "matchedAgent": matched_agent,
            "rule": f"{label}: {winner['pattern']}",
        }

    empty_dis = any(r["type"] == "disallow" and r["pattern"] == "" for r in rules)
    return {
        **bot_meta,
        "status": "allowed",
        "matchedAgent": matched_agent,
        "rule": "Disallow: (vacío — permite)" if empty_dis else "Sin bloqueo en / (permitido)",
    }


def evaluate_documents(robots_res: dict, llms_res: dict, domain: str, jsonld_count: int | None = None) -> dict:
    robots_doc = inspect_text_doc(robots_res, min_len=0, preview_limit=4000)
    llms_doc = inspect_text_doc(llms_res, min_len=40, preview_limit=400)
    robots_unreachable = robots_doc["status"] == 0 or robots_doc["status"] >= 500 or bool(robots_res.get("error"))
    groups = parse_robots_groups(robots_doc["trimmed"]) if robots_doc["found"] else []
    bots = [evaluate_bot(b, groups, robots_doc, robots_unreachable) for b in AI_BOTS]
    has_explicit = (not robots_unreachable) and robots_doc["found"] and any(
        b["matchedAgent"] is not None and b["matchedAgent"] != "*" for b in bots
    )
    score = (
        (0 if robots_unreachable else sum(20 for b in bots if b["role"] == "search" and b["status"] == "allowed"))
        + (25 if llms_doc["found"] else 0)
        + (15 if has_explicit else 0)
    )

    payload = {
        "domain": domain,
        "score": score,
        "hasExplicitAiRules": has_explicit,
        "robots": {
            "found": robots_doc["found"],
            "unreachable": robots_unreachable,
            "status": robots_doc["status"],
            "length": robots_doc["length"],
        },
        "llms": {
            "found": llms_doc["found"],
            "status": llms_doc["status"],
            "length": llms_doc["length"],
        },
        "bots": bots,
    }
    if jsonld_count is not None:
        payload["jsonldBlocks"] = jsonld_count
    return payload


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Stdlib-only RFC 9309 AI crawler & /llms.txt validator (aligned with aiBotsCheck.mjs)."
    )
    ap.add_argument("target", nargs="?", help="Dominio público (ej. sustentaweb.cl). Omitir si usas --robots-file.")
    ap.add_argument("--robots-file", type=Path, help="Evalúa un robots.txt local sin realizar peticiones de red.")
    ap.add_argument("--llms-file", type=Path, help="Evalúa un llms.txt local en modo offline.")
    ap.add_argument("--json", action="store_true", help="Imprime salida JSON estructurada.")
    args = ap.parse_args()

    if args.robots_file:
        robots_text = args.robots_file.read_text(encoding="utf-8")
        llms_text = args.llms_file.read_text(encoding="utf-8") if args.llms_file else ""
        result = evaluate_documents(
            {"status": 200, "content_type": "text/plain", "text": robots_text},
            {"status": 200 if llms_text else 404, "content_type": "text/plain", "text": llms_text},
            domain="offline-file",
        )
    else:
        if not args.target:
            ap.error("Especifica un dominio o --robots-file.")
        domain = normalize_domain(args.target)
        err = validate_public_domain(domain)
        if err:
            print(f"Error: {err}", file=sys.stderr)
            return 2
        robots_res = fetch_target(f"https://{domain}/robots.txt")
        llms_res = fetch_target(f"https://{domain}/llms.txt")
        if robots_res.get("ssrf_blocked") or llms_res.get("ssrf_blocked"):
            print("Error: destino o redirección bloqueada por validación SSRF.", file=sys.stderr)
            return 2
        home_res = fetch_target(f"https://{domain}/")
        jsonld_count = (
            len(re.findall(r'type=["\']application/ld\+json["\']', home_res.get("text", ""), re.I))
            if home_res.get("status") == 200
            else None
        )
        result = evaluate_documents(robots_res, llms_res, domain=domain, jsonld_count=jsonld_count)

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"Dominio: {result['domain']} | Score GEO/RFC9309: {result['score']}/100")
        if "jsonldBlocks" in result:
            print(f"JSON-LD bloques en home: {result['jsonldBlocks']}")
        print(
            f"/llms.txt: {'OK (' + str(result['llms']['length']) + ' chars)' if result['llms']['found'] else 'Ausente o inválido'} "
            f"(HTTP {result['llms']['status']})"
        )
        print(f"/robots.txt (HTTP {result['robots']['status']}, explicitAI={result['hasExplicitAiRules']}):")
        for b in result["bots"]:
            print(f"  - {b['bot']:17s} [{b['role']:8s}]: {b['status']:8s} ({b['rule']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
