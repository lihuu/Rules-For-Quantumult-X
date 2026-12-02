#!/usr/bin/env python3
"""Build the two public domain-list formats from the ordered personal rules."""
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent
ROUTES = ("block", "direct", "proxy", "alternate", "failover")
RULE_TYPES = {"exact": ("DOMAIN", "host"), "suffix": ("DOMAIN-SUFFIX", "host-suffix")}
DOMAIN = re.compile(r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]{1,62}")
PRIVATE_SUFFIXES = ("arpa", "internal", "local", "localhost", "lan", "test", "example", "invalid", "ts.net")


def build():
    source = json.loads((ROOT / "rules.json").read_text(encoding="utf-8"))
    if tuple(source) != ROUTES:
        raise ValueError("Keep the documented policy order and route names.")
    output = {}
    for route, entries in source.items():
        seen = set()
        for kind, name in entries:
            if kind not in RULE_TYPES or not DOMAIN.fullmatch(name) or any(
                name == suffix or name.endswith("." + suffix) for suffix in PRIVATE_SUFFIXES
            ):
                raise ValueError("Only exact public hostnames and public domain suffixes are accepted.")
            if (kind, name) in seen:
                raise ValueError(f"Duplicate rule in {route}.")
            seen.add((kind, name))
        output[Path("shadowrocket") / f"{route}.list"] = "".join(
            f"{RULE_TYPES[kind][0]},{name}\n" for kind, name in entries
        )
        output[Path("quanx") / f"{route}.list"] = "".join(
            f"{RULE_TYPES[kind][1]}, {name}, proxy\n" for kind, name in entries
        )
    for path, contents in output.items():
        target = ROOT / path
        target.parent.mkdir(exist_ok=True)
        target.write_text(contents, encoding="utf-8")


if __name__ == "__main__":
    build()
