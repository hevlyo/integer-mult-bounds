#!/usr/bin/env python3
"""Bind six superseded status blocks to the checkpoint decimal they state.

The live opening of docs/research/current-status.md keeps the selected record.
Each named historical block must link its own frozen checkpoint, state that
checkpoint's decimal, and leave certificates/selected-result.json unlinked.
Three in-memory edits must fail. Checkpoint files are read only.
"""

from __future__ import annotations

import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATUS = ROOT / "docs/research/current-status.md"
SELECTED = ROOT / "certificates/selected-result.json"

LIVE_HEADING = "# Current reviewed status"
LIVE_END = "# Historical status through #1042"
SECTIONS = (
    ("# Superseded status through #890", "certificates/checkpoints/frontier890.json"),
    ("# Superseded status through #799", "certificates/checkpoints/frontier799.json"),
    ("# Superseded status through #626", "certificates/checkpoints/k492626.json"),
    ("# Superseded status through #617", "certificates/checkpoints/cold617.json"),
    ("# Superseded status through #599", "certificates/checkpoints/hyperplane596.json"),
    ("## Superseded status snapshot through #588", "certificates/checkpoints/family588.json"),
)
INCIDENTAL = {
    "# Superseded status through #799": "certificates/checkpoints/frontier741.json",
    "## Superseded status snapshot through #588": "certificates/checkpoints/post-center535.json",
}


def load_json(path):
    return json.loads(path.read_text())


def section_lines(lines, heading):
    matches = [i for i, line in enumerate(lines) if line == heading]
    if len(matches) != 1:
        raise ValueError(f"{heading!r} occurs {len(matches)} times")
    start = matches[0]
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if lines[index].startswith("# ") or lines[index].startswith("## "):
            end = index
            break
    return lines[start:end]


def live_lines(lines):
    start = lines.index(LIVE_HEADING)
    end = lines.index(LIVE_END)
    if end <= start:
        raise ValueError("live status block is empty")
    return lines[start:end]


def relative_target(path):
    return f"(../../{path})"


def checkpoint_link(path):
    return f"]{relative_target(path)}"


def stated_link(path):
    target = relative_target(path)
    return (
        f"[Checkpoint record]{target}",
        f"[checkpoint record]{target}",
    )


def audit(lines, checkpoints, selected):
    errors = []
    live = "\n".join(live_lines(lines))
    live_decimal = selected["decimal"]
    if f"**{live_decimal}**" not in live:
        errors.append(f"live section does not state selected decimal {live_decimal}")
    live_target = checkpoint_link("certificates/selected-result.json")
    if live.count(live_target) != 1:
        errors.append("live section must link the selected record once")
    if "certificates/checkpoints/" in live:
        errors.append("live section must not link a historical checkpoint")

    seen_decimals = []
    for heading, path in SECTIONS:
        body = "\n".join(section_lines(lines, heading))
        record = checkpoints[path]
        decimal = record["decimal"]
        kappa = record["kappa"]
        seen_decimals.append(decimal)
        if Fraction(kappa) != Decimal(decimal):
            errors.append(f"{path} kappa and decimal disagree")
        if decimal not in body:
            errors.append(f"{heading} does not state {decimal}")
        labels = stated_link(path)
        if sum(body.count(label) for label in labels) != 1:
            errors.append(f"{heading} must link {path} once as its checkpoint record")
        if "selected-result.json" in body:
            errors.append(f"{heading} still links selected-result.json")
        incidental = INCIDENTAL.get(heading)
        if incidental:
            other = checkpoints[incidental]["decimal"]
            if other == decimal:
                errors.append(f"{heading} incidental checkpoint repeats the stated decimal")
            if checkpoint_link(incidental) not in body:
                errors.append(f"{heading} lost its incidental checkpoint link")
    if live_decimal in seen_decimals:
        errors.append("a superseded decimal equals the live selected decimal")
    if len(set(seen_decimals)) != len(seen_decimals):
        errors.append("two superseded blocks state the same decimal")
    return errors


def require_failure(lines, checkpoints, selected, needle):
    errors = audit(lines, checkpoints, selected)
    if not any(needle in error for error in errors):
        joined = "; ".join(errors) if errors else "no errors"
        raise SystemExit(f"control {needle!r} did not fail; got {joined}")


def main():
    lines = STATUS.read_text().splitlines()
    selected = load_json(SELECTED)
    paths = [path for _, path in SECTIONS]
    paths.extend(INCIDENTAL.values())
    checkpoints = {path: load_json(ROOT / path) for path in paths}
    errors = audit(lines, checkpoints, selected)
    if errors:
        raise SystemExit("\n".join(errors))

    replaced = [
        line.replace(
            checkpoint_link("certificates/checkpoints/frontier890.json"),
            checkpoint_link("certificates/selected-result.json"),
        )
        for line in lines
    ]
    require_failure(replaced, checkpoints, selected, "still links selected-result.json")

    wrong = [
        line.replace(
            checkpoint_link("certificates/checkpoints/frontier890.json"),
            checkpoint_link("certificates/checkpoints/frontier799.json"),
        )
        for line in lines
    ]
    require_failure(wrong, checkpoints, selected, "must link certificates/checkpoints/frontier890.json")

    drifted = {path: dict(record) for path, record in checkpoints.items()}
    drifted["certificates/checkpoints/frontier890.json"]["decimal"] = "0.5"
    require_failure(lines, drifted, selected, "kappa and decimal disagree")

    summary = {
        "status": "PASS_SUPERSEDED_CHECKPOINT_LINKS",
        "live_decimal": selected["decimal"],
        "checkpoints": {
            path: checkpoints[path]["decimal"] for _, path in SECTIONS
        },
        "controls": [
            "selected-record link in the #890 block",
            "frontier799 link in the #890 block",
            "frontier890 decimal 0.5 against its pinned kappa",
        ],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    print("PASS_SUPERSEDED_CHECKPOINT_LINKS")


if __name__ == "__main__":
    main()
