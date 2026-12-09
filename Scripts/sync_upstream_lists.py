#!/usr/bin/env python3
"""Mirror and merge selected upstream Shadowrocket rule lists under the unified Generated prefix."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess


ACL4SSR_CHINA_DOMAIN = (
    "https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/ChinaDomain.list"
)
SYNLENCE_BASE = (
    "https://raw.githubusercontent.com/SynlenceLab/SynlenceRule/main/Rules/Shadowrocket"
)
SYNLENCE_CHINA_FULL = f"{SYNLENCE_BASE}/China/China.list"
SYNLENCE_CN_APPS = (
    "WeChat",
    "Baidu",
    "BiliBili",
    "DouYin",
    "XiaoHongShu",
    "Zhihu",
    "Sina",
    "NetEaseMusic",
    "DouBan",
)

QUANX_MAP = {
    "DOMAIN": "host",
    "DOMAIN-SUFFIX": "host-suffix",
    "DOMAIN-KEYWORD": "host-keyword",
    "IP-CIDR": "ip-cidr",
    "IP-CIDR6": "ip6-cidr",
    "USER-AGENT": "user-agent",
}

ALLOWED_SR_PREFIXES = (
    "DOMAIN,",
    "DOMAIN-SUFFIX,",
    "DOMAIN-KEYWORD,",
    "DOMAIN-WILDCARD,",
    "IP-CIDR,",
    "IP-CIDR6,",
    "USER-AGENT,",
    "URL-REGEX,",
)


def fetch_text(url: str) -> str:
    return subprocess.run(
        [
            "curl",
            "-fsSL",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "--connect-timeout",
            "15",
            "--max-time",
            "90",
            "--retry",
            "2",
            url,
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def parse_sr_lines(raw: str) -> list[str]:
    out = []
    for line in raw.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        clean = s.split("#", 1)[0].strip()
        if clean and clean.startswith(ALLOWED_SR_PREFIXES):
            out.append(clean)
    return out


def to_quanx_lines(sr_lines: list[str], policy: str = "direct") -> list[str]:
    out = []
    for line in sr_lines:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 2:
            continue
        qtype = QUANX_MAP.get(parts[0])
        if not qtype:
            continue
        val = parts[1]
        out.append(f"{qtype}, {val}, {policy}")
    return out


def dedupe(lines: list[str]) -> list[str]:
    return list(dict.fromkeys(lines))


def write_pair(output: Path, name: str, sr_lines: list[str], policy: str = "direct") -> int:
    if not sr_lines:
        raise ValueError(f"Empty upstream rule list: {name}")
    sr_path = output / "shadowrocket" / f"{name}.list"
    qx_path = output / "quanx" / f"{name}.list"
    sr_path.parent.mkdir(parents=True, exist_ok=True)
    qx_path.parent.mkdir(parents=True, exist_ok=True)
    sr_path.write_text("\n".join(sr_lines) + "\n", encoding="utf-8")
    qx_lines = dedupe(to_quanx_lines(sr_lines, policy=policy))
    qx_path.write_text("\n".join(qx_lines) + "\n", encoding="utf-8")
    return len(sr_lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    urls = {
        "acl4ssr_china_domain": ACL4SSR_CHINA_DOMAIN,
        "synlence_china_full": SYNLENCE_CHINA_FULL,
    }
    for app in SYNLENCE_CN_APPS:
        urls[f"synlence_{app.lower()}"] = f"{SYNLENCE_BASE}/{app}/{app}.list"

    with ThreadPoolExecutor(max_workers=6) as pool:
        fetched = dict(zip(urls.keys(), pool.map(fetch_text, urls.values())))

    china_domain = dedupe(parse_sr_lines(fetched["acl4ssr_china_domain"]))
    china_full = dedupe(parse_sr_lines(fetched["synlence_china_full"]))

    china_lite_raw = list(china_domain)
    for app in SYNLENCE_CN_APPS:
        china_lite_raw.extend(parse_sr_lines(fetched[f"synlence_{app.lower()}"]))
    china_lite = dedupe(china_lite_raw)

    summary = {
        "china-domain": write_pair(args.output, "china-domain", china_domain, policy="direct"),
        "china-lite": write_pair(args.output, "china-lite", china_lite, policy="direct"),
        "china-full": write_pair(args.output, "china-full", china_full, policy="direct"),
    }
    print(json.dumps({"upstream_mirrors": summary}, sort_keys=True))


if __name__ == "__main__":
    main()
