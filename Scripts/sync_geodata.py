#!/usr/bin/env python3
"""Export the public GeoSite and GeoIP sets used by the subscription index."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import ipaddress
import json
from pathlib import Path
import re
import subprocess


UPSTREAM = "Loyalsoldier/v2ray-rules-dat"
SITE_SETS = {"twitter": "twitter", "x": "x", "anthropic": "claude",
             "openai": "openai", "github": "github", "telegram": "telegram",
             "cn": "geosite-cn", "private": "geosite-private",
             "xai": "xai", "cursor": "cursor",
             "google-gemini": "google-gemini",
             "google-deepmind": "google-deepmind",
             "google-play": "google-play"}
# Combined public lists synced daily from upstream GeoSite + explicit DAE-aligned rules.
FAMILY_SETS = {
    "x-family": ("twitter", "x", "xai", "cursor"),
    "isp-exit": ("google-gemini", "google-deepmind", "google-play", "twitter", "x", "xai", "cursor"),
    "google-and-siri": (),
    "proxy-common": ("openai", "claude", "github", "telegram"),
}
FAMILY_EXTRA_RULES = {
    "isp-exit": (
        # Google Account / Auth / Billing & unified Google APIs
        ("DOMAIN", "accounts.google.com"),
        ("DOMAIN", "myaccount.google.com"),
        ("DOMAIN", "accounts.youtube.com"),
        ("DOMAIN", "pay.google.com"),
        ("DOMAIN", "payments.google.com"),
        ("DOMAIN-SUFFIX", "googleapis.com"),
        ("DOMAIN-SUFFIX", "clients6.google.com"),
        # Google AI (Gemini / DeepMind / AI Studio / NotebookLM / Antigravity / Colab) & Play
        ("DOMAIN-SUFFIX", "gemini.google.com"),
        ("DOMAIN-SUFFIX", "bard.google.com"),
        ("DOMAIN", "aistudio.google.com"),
        ("DOMAIN", "makersuite.google.com"),
        ("DOMAIN-SUFFIX", "ai.google.dev"),
        ("DOMAIN-SUFFIX", "deepmind.google"),
        ("DOMAIN-SUFFIX", "deepmind.com"),
        ("DOMAIN-SUFFIX", "generativeai.google"),
        ("DOMAIN-SUFFIX", "labs.google"),
        ("DOMAIN-SUFFIX", "notebooklm.google.com"),
        ("DOMAIN-SUFFIX", "notebooklm.google"),
        ("DOMAIN-SUFFIX", "antigravity.google"),
        ("DOMAIN", "colab.research.google.com"),
        ("DOMAIN-SUFFIX", "colab.google"),
        ("DOMAIN-SUFFIX", "colab.dev"),
        ("DOMAIN-SUFFIX", "play.google.com"),
        # Meta / Facebook / Muse
        ("DOMAIN-SUFFIX", "facebook.com"),
        ("DOMAIN-SUFFIX", "facebook.net"),
        ("DOMAIN-SUFFIX", "fb.com"),
        ("DOMAIN-SUFFIX", "fbcdn.net"),
        ("DOMAIN-SUFFIX", "fbsbx.com"),
        ("DOMAIN-SUFFIX", "fb.watch"),
        ("DOMAIN-SUFFIX", "messenger.com"),
        ("DOMAIN-SUFFIX", "m.me"),
        ("DOMAIN-SUFFIX", "meta.com"),
        ("DOMAIN-SUFFIX", "meta.ai"),
        ("DOMAIN-SUFFIX", "muse.ai"),
    ),
    "google-and-siri": (
        # Remaining Google core + gstatic (must precede geosite-cn)
        ("DOMAIN-KEYWORD", "google"),
        ("DOMAIN-SUFFIX", "gmail.com"),
        ("DOMAIN-SUFFIX", "youtube.com"),
        ("DOMAIN-SUFFIX", "youtu.be"),
        ("DOMAIN-SUFFIX", "ytimg.com"),
        ("DOMAIN-SUFFIX", "ggpht.com"),
        ("DOMAIN-SUFFIX", "gvt1.com"),
        ("DOMAIN-SUFFIX", "gvt2.com"),
        ("DOMAIN-SUFFIX", "1e100.net"),
        ("DOMAIN-SUFFIX", "gstatic.com"),
        ("DOMAIN-SUFFIX", "googleusercontent.com"),
        # Apple Intelligence / Siri (must precede geosite-cn)
        ("DOMAIN", "guzzoni.apple.com"),
        ("DOMAIN-SUFFIX", "smoot.apple.com"),
        ("DOMAIN", "api-siri-prod.apple.com"),
        ("DOMAIN", "gspe1-ssl.ls.apple.com"),
        ("DOMAIN", "configuration.ls.apple.com"),
        ("DOMAIN", "apple-relay.apple.com"),
        ("DOMAIN", "apple-relay.cloudflare.com"),
        ("DOMAIN", "apple-relay.fastly-edge.com"),
        ("DOMAIN", "cp4.cloudflare.com"),
        ("DOMAIN", "apple-relay.mask.apple-dns.net"),
        ("DOMAIN", "apple-relay.akamaized.net"),
    ),
}
FAMILY_EXTRA_RULES["proxy-common"] = FAMILY_EXTRA_RULES["google-and-siri"]
IP_SETS = {"cn": "geoip-cn", "private": "geoip-private"}
DOMAIN_TYPES = {0: "DOMAIN-KEYWORD", 2: "DOMAIN-SUFFIX", 3: "DOMAIN"}
QUANX = {"DOMAIN": "host", "DOMAIN-SUFFIX": "host-suffix", "DOMAIN-KEYWORD": "host-keyword",
         "IP-CIDR": "ip-cidr", "IP-CIDR6": "ip6-cidr"}
SAFE_DOMAIN = re.compile(r"[a-zA-Z0-9_.-]+")


def varint(data, offset):
    value = 0
    for shift in range(0, 64, 7):
        if offset == len(data):
            raise ValueError("Truncated protobuf varint")
        byte = data[offset]
        offset += 1
        value |= (byte & 127) << shift
        if byte < 128:
            return value, offset
    raise ValueError("Protobuf varint is too long")


def fields(data):
    offset = 0
    while offset < len(data):
        key, offset = varint(data, offset)
        wire = key & 7
        if wire == 0:
            value, offset = varint(data, offset)
        else:
            if wire == 2:
                size, offset = varint(data, offset)
            elif wire in (1, 5):
                size = 8 if wire == 1 else 4
            else:
                raise ValueError(f"Unsupported protobuf wire type {wire}")
            end = offset + size
            if end > len(data):
                raise ValueError("Truncated protobuf field")
            value, offset = data[offset:end], end
        yield key >> 3, wire, value


def selected(data, names):
    found = {}
    for field, wire, entry in fields(data):
        if (field, wire) != (1, 2):
            raise ValueError("Invalid Geo data list")
        name = next((value.decode().lower() for n, w, value in fields(entry) if (n, w) == (1, 2)), "")
        if name in names:
            if name in found:
                raise ValueError(f"Duplicate category {name}")
            found[name] = entry
    if found.keys() != names.keys():
        raise ValueError(f"Missing categories {names.keys() - found.keys()}")
    return found


def domains(entry, code):
    rules = []
    omitted = 0
    for n, w, domain in fields(entry):
        if (n, w) != (2, 2):
            continue
        kind, value, attributes = 0, "", []
        for field, wire, raw in fields(domain):
            if (field, wire) == (1, 0):
                kind = raw
            elif (field, wire) == (2, 2):
                value = raw.decode()
            elif (field, wire) == (3, 2):
                attributes.extend(v.decode().lower() for a, t, v in fields(raw) if (a, t) == (1, 2))
        if code == "anthropic" and "telemetry" in attributes:
            continue
        if kind in DOMAIN_TYPES and SAFE_DOMAIN.fullmatch(value):
            rules.append((DOMAIN_TYPES[kind], value))
        else:
            omitted += 1
    return list(dict.fromkeys(rules)), omitted


def networks(entry):
    rules = []
    for field, wire, raw in fields(entry):
        if (field, wire) == (3, 0) and raw:
            raise ValueError("Cannot export an inverse GeoIP category")
        if (field, wire) != (2, 2):
            continue
        item = {n: value for n, _, value in fields(raw)}
        net = ipaddress.ip_network((ipaddress.ip_address(item[1]), item.get(2, 0)))
        rules.append(("IP-CIDR" if net.version == 4 else "IP-CIDR6", str(net)))
    return list(dict.fromkeys(rules)), 0


def export(site, ip):
    categories = {
        SITE_SETS[code]: domains(entry, code) for code, entry in selected(site, SITE_SETS).items()
    }
    categories.update({IP_SETS[code]: networks(entry) for code, entry in selected(ip, IP_SETS).items()})
    files, coverage = {}, {}
    for name, (rules, omitted) in sorted(categories.items()):
        if not rules:
            raise ValueError(f"Empty category {name}")
        coverage[name] = {"rules": len(rules), "unsupported": omitted}
        files[f"shadowrocket/{name}.list"] = "".join(f"{kind},{value}\n" for kind, value in rules)
        files[f"quanx/{name}.list"] = "".join(f"{QUANX[kind]}, {value}, proxy\n" for kind, value in rules)
    for name, members in FAMILY_SETS.items():
        merged, seen = [], set()
        for kind, value in FAMILY_EXTRA_RULES.get(name, ()):
            if (kind, value) not in seen:
                seen.add((kind, value))
                merged.append((kind, value))
        for member in members:
            for kind, value in categories[member][0]:
                if (kind, value) not in seen:
                    seen.add((kind, value))
                    merged.append((kind, value))
        if not merged:
            raise ValueError(f"Empty family set {name}")
        coverage[name] = {"rules": len(merged), "members": list(members)}
        if name in FAMILY_EXTRA_RULES:
            coverage[name]["extra_rules"] = len(FAMILY_EXTRA_RULES[name])
        files[f"shadowrocket/{name}.list"] = "".join(f"{kind},{value}\n" for kind, value in merged)
        files[f"quanx/{name}.list"] = "".join(f"{QUANX[kind]}, {value}, proxy\n" for kind, value in merged)
    return files, coverage


def fetch(url):
    return subprocess.run(
        ["curl", "-fsSL", "--proto", "=https", "--proto-redir", "=https",
         "--connect-timeout", "15", "--max-time", "90", "--retry", "2", url],
        check=True, capture_output=True,
    ).stdout


def download(tag, name):
    base = f"https://github.com/{UPSTREAM}/releases/download/{tag}/{name}"
    raw = fetch(base)
    expected = re.fullmatch(rb"([0-9a-fA-F]{64})(?:\s+\*?" + re.escape(name.encode()) + rb")?\s*",
                            fetch(base + ".sha256sum"))
    digest = hashlib.sha256(raw).hexdigest()
    if not expected or expected[1].decode().lower() != digest:
        raise ValueError(f"Invalid upstream SHA-256 for {name}")
    return raw, digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    tag = json.loads(fetch(f"https://api.github.com/repos/{UPSTREAM}/releases/latest"))["tag_name"]
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", tag):
        raise ValueError("Invalid upstream release tag")
    names = ("geosite.dat", "geoip.dat")
    with ThreadPoolExecutor(2) as pool:
        (site, site_sha), (ip, ip_sha) = pool.map(lambda name: download(tag, name), names)
    files, coverage = export(site, ip)
    manifest = {"source": UPSTREAM, "release": tag, "sha256": dict(zip(names, (site_sha, ip_sha))),
                "rules": coverage}
    files["manifest.json"] = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    for rel, content in files.items():
        path = args.output / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    print(json.dumps(manifest, sort_keys=True))


if __name__ == "__main__":
    main()
