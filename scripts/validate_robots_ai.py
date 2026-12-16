"""Zero-dependency SSRF-hardened RFC 9309 AI crawler and /llms.txt readiness validator."""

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

AI_BOTS = (
    "OAI-SearchBot",
    "PerplexityBot",
    "ClaudeBot",
    "GPTBot",
    "Google-Extended",
    "Applebot-Extended",
    "CCBot",
)


def assert_public_host(hostname: str) -> str:
    """Resolve hostname via DNS and reject private, loopback, or reserved IPs."""
    infos = socket.getaddrinfo(hostname, 443, proto=socket.IPPROTO_TCP)
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved:
            raise ValueError(f"Blocked non-public IP for {hostname}: {ip}")
    return infos[0][4][0]


class SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Validate every redirect hop against public IP rules."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urllib.parse.urlparse(newurl)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise ValueError(f"Blocked redirect URL scheme: {newurl}")
        assert_public_host(parsed.hostname)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_text(url: str, timeout: float = 4.0) -> tuple[int, str]:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError(f"Invalid URL: {url}")
    assert_public_host(parsed.hostname)
    opener = urllib.request.build_opener(SafeRedirectHandler())
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "SustentaWeb-RFC9309-OpenValidator/1.0 (+https://sustentaweb.cl/herramientas/generador-llms-txt-geo/#validador-ia)"},
    )
    try:
        with opener.open(req, timeout=timeout) as resp:
            raw = resp.read(262144)
            return resp.status, raw.decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, ""


def evaluate_robots(robots_txt: str) -> tuple[int, dict[str, str]]:
    """Evaluate RFC 9309 user-agent rules for 7 tracked AI bots (max 75 pts)."""
    blocks: dict[str, list[tuple[str, str]]] = {}
    current_agents: list[str] = []
    for raw in robots_txt.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            if not raw.strip():
                current_agents = []
            continue
        k, v = [p.strip() for p in line.split(":", 1)]
        kl = k.lower()
        if kl == "user-agent":
            current_agents.append(v.lower())
            blocks.setdefault(v.lower(), [])
        elif kl in ("allow", "disallow") and current_agents:
            for ag in current_agents:
                blocks.setdefault(ag, []).append((kl, v))

    bot_status: dict[str, str] = {}
    explicit_count = 0
    search_allowed = 0
    for bot in AI_BOTS:
        bl = bot.lower()
        rules = blocks.get(bl)
        explicit = rules is not None
        if explicit:
            explicit_count += 1
        active_rules = rules if explicit else blocks.get("*", [])
        root_blocked = False
        best_len = -1
        for rule_type, path in active_rules:
            if path in ("/", "") or path.startswith("/"):
                match_len = len(path) if (path == "/" or path == "") else -1
                if path == "" and rule_type == "disallow":
                    match_len = 0
                if match_len >= best_len:
                    best_len = match_len
                    root_blocked = (rule_type == "disallow" and path == "/")
        state = ("Blocked" if root_blocked else "Allowed") + (" (explicit)" if explicit else " (implicit)")
        bot_status[bot] = state
        if bot in ("OAI-SearchBot", "PerplexityBot", "ClaudeBot") and not root_blocked:
            search_allowed += 1

    # 60 base points when public AI search isn't blocked + 15 for explicit directives
    if not robots_txt:
        score = 60
    elif search_allowed == 0:
        score = 0
    else:
        score = round(60 * (search_allowed / 3)) + (15 if explicit_count > 0 else 0)
    return score, bot_status


def check_domain(domain: str) -> dict:
    clean = re.sub(r"^https?://", "", domain.strip()).split("/")[0].lower()
    r_status, r_body = fetch_text(f"https://{clean}/robots.txt")
    l_status, l_body = fetch_text(f"https://{clean}/llms.txt")

    robots_ok = r_status == 200
    llms_ok = l_status == 200 and len(l_body.strip()) >= 20
    bots_score, bots = evaluate_robots(r_body if robots_ok else "")
    total_score = min(100, bots_score + (25 if llms_ok else 0))

    return {
        "domain": clean,
        "score": total_score,
        "robots_txt": {"http_status": r_status, "bytes": len(r_body.encode("utf-8")) if robots_ok else 0},
        "llms_txt": {"http_status": l_status, "present": llms_ok, "bytes": len(l_body.encode("utf-8")) if llms_ok else 0},
        "ai_bots": bots,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate /robots.txt AI crawler rules and /llms.txt (RFC 9309).")
    ap.add_argument("domain", help="Target domain (e.g., sustentaweb.cl)")
    args = ap.parse_args()
    print(json.dumps(check_domain(args.domain), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
