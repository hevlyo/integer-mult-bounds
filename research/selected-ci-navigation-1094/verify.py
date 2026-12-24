#!/usr/bin/env python3
"""Check that CI navigation follows the selected #1094 record.

Navigation only. This does not replay the selected construction.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/ci-verification.md"
SELECTED_PATH = ROOT / "certificates/selected-result.json"
README = ROOT / "README.md"
HISTORICAL_RUN = "https://github.com/CrocSwap/integer-mult-bounds/actions/runs/38317651752"
HISTORICAL_COMMIT = "ed49217ad6244f1d3bfe4588f122fa861849739c"
MARKER = "PASS_SELECTED_CI_NAVIGATION_1094"


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def current_and_historical(text):
    marker = "\n## Historical"
    index = text.find(marker)
    require(index != -1, "CI note needs a historical heading after the current section")
    return text[:index], text[index + 1:]


def local_links(section):
    links = set()
    for target in re.findall(r"\]\(([^)]+)\)", section):
        if target.startswith("https://") or target.startswith("http://"):
            continue
        links.add((DOC.parent / target).resolve())
    return links


def check(text, selected, readme):
    require("[CI layout](docs/ci-verification.md)" in readme,
            "README no longer links the CI layout note")
    current, historical = current_and_historical(text)
    require(current.lstrip().startswith("# CI verification"),
            "current section lost the CI verification title")
    require("## Current selected-family replay" in current,
            "current selected-family heading missing")
    require("The selected #543 + #626 composition uses" not in current,
            "current section still calls the #626 composition selected")
    require(f"`{selected['reproduce']}`" in current,
            "current section does not quote the selected reproduce command")
    require("#1094" in current and "#589" in current,
            "current section does not name the selected #589/#1094 composition")
    links = local_links(current)
    require(SELECTED_PATH.resolve() in links, "current section does not link the selected record")
    for field in ("review", "source_manifest", "validation"):
        target = (ROOT / selected[field]).resolve()
        require(target.is_file(), "selected field is missing: " + field)
        require(target in links, "current section does not link selected " + field)
    workflow = (ROOT / ".github/workflows/frontier1094.yml").resolve()
    require(workflow in links, "current section does not link the frontier1094 workflow")
    require("hosted Linux CI pending" in current,
            "current section dropped the dated hosted-CI limitation")
    require("Historical selected-family replay through #626" in historical,
            "historical #626 heading missing")
    require(HISTORICAL_RUN in historical, "historical #626 Linux run URL missing")
    require(HISTORICAL_COMMIT in historical, "historical #626 Linux commit missing")
    require("frontier626.yml" in historical, "historical #626 workflow name missing")
    for path in links:
        require(path.is_file(), "broken current-section link: " + str(path))


def expect_failure(label, text, selected, readme):
    try:
        check(text, selected, readme)
    except SystemExit:
        return
    raise SystemExit("control did not fail: " + label)


def main():
    selected = json.loads(SELECTED_PATH.read_text(encoding="utf-8"))
    require(selected["reproduce"] == "make frontier1094-verify",
            "selected reproduce command is no longer the #1094 replay")
    require(selected["decimal"] == "0.001672660197076918",
            "selected decimal is no longer the #1094 checkpoint")
    text = DOC.read_text(encoding="utf-8")
    readme = README.read_text(encoding="utf-8")
    check(text, selected, readme)

    original = subprocess.check_output(
        ["git", "show", "ef5f39403610d231a0c27e8a6b4f08c10209bcd6:docs/ci-verification.md"],
        cwd=ROOT, encoding="utf-8")
    expect_failure("original #626-current introduction", original, selected, readme)

    stale_command = text.replace("`make frontier1094-verify`", "`make frontier626-verify`", 1)
    expect_failure("stale reproduce command", stale_command, selected, readme)

    missing_record = text.replace("[selected record](../certificates/selected-result.json)",
                                  "selected record", 1)
    expect_failure("missing selected-record link", missing_record, selected, readme)

    wrong_review = text.replace("research/community-batch1099-review.md",
                                "research/community-batch1047-review.md", 1)
    expect_failure("wrong review link", wrong_review, selected, readme)

    dropped_history = text.replace(HISTORICAL_RUN, "https://example.invalid/run", 1)
    expect_failure("deleted historical Linux run", dropped_history, selected, readme)

    print(MARKER)


if __name__ == "__main__":
    sys.exit(main())
