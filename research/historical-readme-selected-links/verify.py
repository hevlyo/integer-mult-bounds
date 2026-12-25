#!/usr/bin/env python3
"""Check that historical README record links follow frozen certificates.

Navigation only. This does not replay any historical construction.
"""
from __future__ import annotations

from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
SELECTED_PATH = ROOT / "certificates/selected-result.json"
MARKER = "PASS_HISTORICAL_README_SELECTED_LINKS"
LIVE_HEADING = "## Current reviewed result:"
SECTIONS = (
    {
        "heading": "## Preceding reviewed result: coordinated frames and completed entrance banks",
        "kappa": "330942774629799/500000000000000000",
        "certificate": "research/coordinated-frames-and-entrance-banks/certificate.json",
        "stale_label": "[Selected record](certificates/selected-result.json)",
    },
    {
        "heading": "## Preceding reviewed result: recycled bit registers and shared cores",
        "kappa": "472154791/1000000000000",
        "certificate": "research/recycled-bit-integration/certificate.json",
        "stale_label": "[Selected record](certificates/selected-result.json)",
    },
    {
        "heading": "## Preceding paired-cube and shared-core construction",
        "kappa": "4609169/10000000000",
        "certificate": "certificates/paired-cube-network.json",
        "stale_label": "[Current result record](certificates/selected-result.json)",
    },
)


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def sections(text):
    parts = re.split(r"(?m)^(?=## )", text)
    found = {}
    for part in parts:
        first = part.splitlines()[0] if part.strip() else ""
        if first.startswith("## "):
            found[first] = part
    return found


def local_links(section):
    links = []
    for target in re.findall(r"\]\(([^)]+)\)", section):
        if target.startswith("https://") or target.startswith("http://"):
            continue
        links.append(target)
    return links


def check(text, selected, certificates):
    found = sections(text)
    live = next((body for heading, body in found.items() if heading.startswith(LIVE_HEADING)), None)
    require(live is not None, "README lost the current reviewed-result heading")
    require("[Selected record](certificates/selected-result.json)" in live,
            "live opening no longer links the selected record")
    require(selected["kappa"] in live.replace("\\frac{", "").replace("}{", "/").replace("}", ""),
            "live opening does not quote the selected kappa fraction")
    require(selected["decimal"] in live, "live opening does not quote the selected decimal")
    require(Fraction(selected["kappa"]) != Fraction(SECTIONS[0]["kappa"]),
            "selected kappa unexpectedly equals a historical README kappa")

    remaining = [target for target in local_links(text) if target == "certificates/selected-result.json"]
    require(remaining == ["certificates/selected-result.json"],
            "README still has a historical selected-result.json link")

    for spec in SECTIONS:
        body = found.get(spec["heading"])
        require(body is not None, "missing historical heading: " + spec["heading"])
        require(spec["kappa"] in body.replace("\\frac{", "").replace("}{", "/").replace("}", ""),
                "historical section lost its stated kappa: " + spec["heading"])
        require("certificates/selected-result.json" not in body,
                "historical section still links the live selected record: " + spec["heading"])
        require(spec["stale_label"] not in body,
                "historical section still uses a current/selected record label: " + spec["heading"])
        require(f"[Historical certificate]({spec['certificate']})" in body,
                "historical section does not link its frozen certificate: " + spec["heading"])
        require(f"[Exact certificate]({spec['certificate']})" in body,
                "historical section lost its exact-certificate link: " + spec["heading"])
        cert = certificates[spec["certificate"]]
        require(cert["kappa"] == spec["kappa"],
                "frozen certificate kappa does not match the README: " + spec["certificate"])
        require(Fraction(cert["kappa"]) == Fraction(spec["kappa"]),
                "frozen certificate kappa is not the stated historical value")
        require((ROOT / spec["certificate"]).is_file(),
                "missing frozen certificate: " + spec["certificate"])


def expect_failure(label, text, selected, certificates):
    try:
        check(text, selected, certificates)
    except SystemExit:
        return
    raise SystemExit("control did not fail: " + label)


def top_level_kappa(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    matches = re.findall(r'(?m)^  "kappa": "([^"]+)"', text)
    require(len(matches) == 1, "expected one top-level kappa in " + path)
    return matches[0]


def load_certificates():
    loaded = {}
    for spec in SECTIONS:
        loaded[spec["certificate"]] = {"kappa": top_level_kappa(spec["certificate"])}
    return loaded


def main():
    selected = json.loads(SELECTED_PATH.read_text(encoding="utf-8"))
    require(selected["kappa"] == "836330098538459/500000000000000000",
            "selected kappa is no longer the #1094 checkpoint")
    require(selected["decimal"] == "0.001672660197076918",
            "selected decimal is no longer the #1094 checkpoint")
    text = README.read_text(encoding="utf-8")
    certificates = load_certificates()
    check(text, selected, certificates)

    original = subprocess.check_output(
        ["git", "show", "ef5f39403610d231a0c27e8a6b4f08c10209bcd6:README.md"],
        cwd=ROOT, encoding="utf-8")
    expect_failure("original historical selected-result links", original, selected, certificates)

    restored_paired = text.replace(
        "[Historical certificate](certificates/paired-cube-network.json)",
        "[Current result record](certificates/selected-result.json)",
        1)
    expect_failure("restored paired-cube current-result link", restored_paired, selected, certificates)

    wrong_round8 = text.replace(
        "[Historical certificate](research/coordinated-frames-and-entrance-banks/certificate.json)",
        "[Historical certificate](certificates/selected-result.json)",
        1)
    expect_failure("round-eight link retargeted to the live selected record",
                   wrong_round8, selected, certificates)

    missing_live = text.replace("[Selected record](certificates/selected-result.json)",
                                "Selected record", 1)
    expect_failure("missing live selected-record link", missing_live, selected, certificates)

    mutated = {path: dict(value) for path, value in certificates.items()}
    mutated["certificates/paired-cube-network.json"]["kappa"] = selected["kappa"]
    expect_failure("paired-cube certificate kappa mutated to the live selected value",
                   text, selected, mutated)

    missing_kappa = {path: dict(value) for path, value in certificates.items()}
    missing_kappa["research/recycled-bit-integration/certificate.json"]["kappa"] = "1/2"
    expect_failure("recycled-bit certificate kappa replaced",
                   text, selected, missing_kappa)

    print(MARKER)


if __name__ == "__main__":
    sys.exit(main())
