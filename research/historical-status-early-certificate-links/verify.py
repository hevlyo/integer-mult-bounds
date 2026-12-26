#!/usr/bin/env python3
"""Check two early historical status blocks against frozen certificates.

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
STATUS = ROOT / "docs/research/current-status.md"
SELECTED_PATH = ROOT / "certificates/selected-result.json"
MARKER = "PASS_HISTORICAL_STATUS_EARLY_CERTIFICATE_LINKS"
LIVE_HEADING = "# Current reviewed status"
LIVE_END = "# Historical status through #1042"
SECTIONS = (
    {
        "heading": "# Selected construction: coordinated frames and completed entrance banks",
        "kappa": "330942774629799/500000000000000000",
        "decimal": "0.000661885549259598",
        "certificate": "research/coordinated-frames-and-entrance-banks/certificate.json",
        "stale_label": "[selected record](../../certificates/selected-result.json)",
        "fresh_label": "[historical certificate](../../research/coordinated-frames-and-entrance-banks/certificate.json)",
    },
    {
        "heading": "# Preceding main: reviewed paired-cube construction",
        "kappa": "4609169/10000000000",
        "decimal": "0.0004609169",
        "certificate": "certificates/paired-cube-network.json",
        "stale_label": "[selected result record](../../certificates/selected-result.json)",
        "fresh_label": "[historical certificate](../../certificates/paired-cube-network.json)",
    },
)


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def section_body(text, heading):
    lines = text.splitlines()
    matches = [i for i, line in enumerate(lines) if line == heading]
    require(len(matches) == 1, "heading occurs %d times: %s" % (len(matches), heading))
    start = matches[0]
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if lines[index].startswith("# "):
            end = index
            break
    return "\n".join(lines[start:end])


def live_body(text):
    lines = text.splitlines()
    require(LIVE_HEADING in lines, "status page lost the live heading")
    require(LIVE_END in lines, "status page lost the historical #1042 heading")
    start = lines.index(LIVE_HEADING)
    end = lines.index(LIVE_END)
    require(end > start, "live status block is empty")
    return "\n".join(lines[start:end])


def top_level_kappa(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    matches = re.findall(r'(?m)^  "kappa": "([^"]+)"', text)
    require(len(matches) == 1, "expected one top-level kappa in " + path)
    return matches[0]


def checkpoint_kappas():
    found = []
    folder = ROOT / "certificates/checkpoints"
    for path in sorted(folder.glob("*.json")):
        text = path.read_text(encoding="utf-8")
        matches = re.findall(r'(?m)^  "kappa": "([^"]+)"', text)
        if matches:
            found.append((path.name, matches[0]))
    return found


def check(text, selected, certificates):
    live = live_body(text)
    require("[Selected record](../../certificates/selected-result.json)" in live,
            "live opening no longer links the selected record")
    require(selected["decimal"] in live, "live opening does not quote the selected decimal")
    require(Fraction(selected["kappa"]) != Fraction(SECTIONS[0]["kappa"]),
            "selected kappa unexpectedly equals the round-eight historical kappa")
    require(Fraction(selected["kappa"]) != Fraction(SECTIONS[1]["kappa"]),
            "selected kappa unexpectedly equals the paired-cube historical kappa")

    stored = {kappa for _, kappa in checkpoint_kappas()}
    for spec in SECTIONS:
        require(spec["kappa"] not in stored,
                "a checkpoint file now stores this historical kappa: " + spec["kappa"])
        body = section_body(text, spec["heading"])
        require(spec["kappa"] in body, "historical block lost its stated kappa: " + spec["heading"])
        require(spec["decimal"] in body, "historical block lost its stated decimal: " + spec["heading"])
        require("certificates/selected-result.json" not in body,
                "historical block still links the live selected record: " + spec["heading"])
        require(spec["stale_label"] not in body,
                "historical block still uses a selected-record label: " + spec["heading"])
        require(spec["fresh_label"] in body,
                "historical block does not link its frozen certificate: " + spec["heading"])
        cert = certificates[spec["certificate"]]
        require(cert["kappa"] == spec["kappa"],
                "frozen certificate kappa does not match the status block: " + spec["certificate"])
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
    text = STATUS.read_text(encoding="utf-8")
    certificates = load_certificates()
    check(text, selected, certificates)

    original = subprocess.check_output(
        ["git", "show", "ef5f39403610d231a0c27e8a6b4f08c10209bcd6:docs/research/current-status.md"],
        cwd=ROOT, encoding="utf-8")
    expect_failure("original historical selected-result links", original, selected, certificates)

    restored_round8 = text.replace(
        SECTIONS[0]["fresh_label"],
        SECTIONS[0]["stale_label"],
        1)
    expect_failure("restored coordinated-frames selected-record link",
                   restored_round8, selected, certificates)

    restored_paired = text.replace(
        SECTIONS[1]["fresh_label"],
        SECTIONS[1]["stale_label"],
        1)
    expect_failure("restored paired-cube selected-result-record link",
                   restored_paired, selected, certificates)

    wrong_round8 = text.replace(
        SECTIONS[0]["fresh_label"],
        "[historical certificate](../../certificates/selected-result.json)",
        1)
    expect_failure("round-eight link retargeted to the live selected record",
                   wrong_round8, selected, certificates)

    missing_live = text.replace("[Selected record](../../certificates/selected-result.json)",
                                "Selected record", 1)
    expect_failure("missing live selected-record link", missing_live, selected, certificates)

    mutated = {path: dict(value) for path, value in certificates.items()}
    mutated["certificates/paired-cube-network.json"]["kappa"] = selected["kappa"]
    expect_failure("paired-cube certificate kappa mutated to the live selected value",
                   text, selected, mutated)

    replaced = {path: dict(value) for path, value in certificates.items()}
    replaced["research/coordinated-frames-and-entrance-banks/certificate.json"]["kappa"] = "1/2"
    expect_failure("round-eight certificate kappa replaced",
                   text, selected, replaced)

    print(MARKER)


if __name__ == "__main__":
    sys.exit(main())
