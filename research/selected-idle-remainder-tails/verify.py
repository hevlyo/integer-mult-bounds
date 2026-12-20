#!/usr/bin/env python3
"""Recompute selected T16 idle-remainder tails and test the pinned frame receipt.

Standard library only. Does not import the emitter, controller audit, invoice,
or owner constructor. The selected owner map, phase table, parent template and
published replay receipt are hash-pinned inputs.
"""
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
V, T = 112, 16
OWNERS = ROOT / "research/complex-t16-rare-pattern-exchanges/data/OWNERS.json.gz"
PHASES = ROOT / "research/community-k492-audit/pr622/replay/baseline558/complex-global/base/work/complex-nine-native/DATA-PHASES.json"
PARENT = ROOT / "research/complex-k492-owner-repair/vendor/multicold/vendor/pr558/vendor/pr552/complex-global/vendor535/inputs/ROUND20-PARENT-TEMPLATE.json.gz"
REPLAY = ROOT / "research/community-frontier1094-audit/REPLAY.json"
SELECTED = ROOT / "research/community-frontier1094-audit/SELECTED-SOURCE.json"
HIST_RECEIPT = ROOT / "research/gauge44-slots-t16/evidence/audit/IDLE-REMAINDER-FRAMES.json"
HIST_FRAMES = ROOT / "research/gauge44-slots-t16/evidence/global/IDLE-REMAINDER-FRAMES.json.gz"
HIST_OWNERS = ROOT / "research/gauge44-slots-t16/evidence/audit/OWNERS-AND-PROFILE.json"
AUDIT = ROOT / "research/gauge44-slots-t16/code/audit_allcold.py"
INVOICE = ROOT / "research/gauge44-slots-t16/code/invoice_allcold.py"
VERIFY_T16 = ROOT / "research/gauge44-slots-t16/verify_t16.py"
PINS = {
    OWNERS: "research/complex-t16-rare-pattern-exchanges/data/OWNERS.json.gz",
    PHASES: "research/community-k492-audit/pr622/replay/baseline558/complex-global/base/work/complex-nine-native/DATA-PHASES.json",
    PARENT: "research/complex-k492-owner-repair/vendor/multicold/vendor/pr558/vendor/pr552/complex-global/vendor535/inputs/ROUND20-PARENT-TEMPLATE.json.gz",
    REPLAY: "research/community-frontier1094-audit/REPLAY.json",
    SELECTED: "research/community-frontier1094-audit/SELECTED-SOURCE.json",
    HIST_RECEIPT: "research/gauge44-slots-t16/evidence/audit/IDLE-REMAINDER-FRAMES.json",
    HIST_FRAMES: "research/gauge44-slots-t16/evidence/global/IDLE-REMAINDER-FRAMES.json.gz",
    HIST_OWNERS: "research/gauge44-slots-t16/evidence/audit/OWNERS-AND-PROFILE.json",
    AUDIT: "research/gauge44-slots-t16/code/audit_allcold.py",
    INVOICE: "research/gauge44-slots-t16/code/invoice_allcold.py",
    VERIFY_T16: "research/gauge44-slots-t16/verify_t16.py",
}


def require(ok, message):
    if not ok:
        raise SystemExit("FAIL: " + message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def child_axes(phases, port, child):
    rec = phases["recipes"][port]["idle_children"]
    node = rec[str(child)] if str(child) in rec else rec[child]
    return list(map(int, node["orthogonal_axes"]))


def geometry(parent):
    rank = {c["child"]: c["rank"] for c in parent["idle_children"]}
    place = {}
    for event in parent["execution_schedule"]:
        if event["kind"] == "idle_cover_sweep":
            for side, child in enumerate(event["child_indices"]):
                if child in rank:
                    place[child] = (event["pair"], side)
    require(set(place) == set(rank), "idle child placement")
    return rank, place


def occupy(roles, rank, expected=None):
    used = defaultdict(set)
    if expected is not None:
        require(len(roles) == expected, "selected role count")
    for role in roles:
        key = (role["owner_replica"], role["child"], role["port"])
        require(role["child"] in rank, "unknown idle child")
        cells = set(range(role["offset"], role["offset"] + role["width"]))
        require(role["offset"] >= 0 and role["offset"] + role["width"] <= rank[role["child"]], "slice capacity")
        require(not used[key] & cells, "overlapping hosted slice")
        used[key] |= cells
    return used


def remainder_frames(used, rank, place, phases):
    frames = []
    idle = Counter()
    hosted_bins = full = gaps = overlaps = 0
    for replica in range(T):
        for child, capacity in rank.items():
            for port in range(V):
                cells = used[replica, child, port]
                if cells:
                    hosted_bins += 1
                if cells != set(range(len(cells))):
                    gaps += 1
                    continue
                left = capacity - len(cells)
                if left == 0:
                    full += 1
                    continue
                idle[left] += 1
                axes = child_axes(phases, port, child)
                require(len(axes) == capacity, "phase axis length")
                prefix, tail = axes[: len(cells)], axes[len(cells) :]
                if set(prefix) & set(tail) or len(tail) != left or len(set(tail)) != left:
                    overlaps += 1
                pair, side = place[child]
                frames.append(
                    dict(
                        child=child,
                        family=replica * 896 + (2 * pair + side) * V + port,
                        hosted=len(cells),
                        orthogonal_axes=tail,
                        pending_offset=len(cells),
                        port=port,
                        rank=left,
                        replica=replica,
                        replicas=1,
                    )
                )
    return frames, idle, dict(hosted_bins=hosted_bins, full=full, gaps=gaps, overlaps=overlaps)


def frame_digest(frames):
    raw = json.dumps(frames, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest(), raw


def consumers_ignore_export():
    needles = ("IDLE-REMAINDER-FRAMES", "uncompressed_frames_sha256")
    for path in (INVOICE, VERIFY_T16):
        text = path.read_text()
        require(all(needle not in text for needle in needles), path.name + " reads the frame export")
    audit = AUDIT.read_text()
    require("IDLE-REMAINDER-FRAMES.json.gz" in audit and "tail=axes[z['pending_offset']:]" in audit,
            "controller audit no longer writes the derived tail export")
    require("assert len(tail)==z['rank']" in audit, "controller export length check missing")


def main():
    sources = {row["path"]: row["sha256"] for row in json.loads((HERE / "SOURCES.json").read_text())["files"]}
    for path, name in PINS.items():
        require(sha(path) == sources[name], "pin " + name)
    require(sha(PHASES) == "c5916ff312678f12aba403847643fbbc29f643acec60bdf836fa56cd3e8251fa", "phase pin")

    parent, phases, roles = read(PARENT), read(PHASES), read(OWNERS)
    replay = read(REPLAY)
    selected = read(SELECTED)
    rank, place = geometry(parent)
    used = occupy(roles, rank, 69120)
    frames, idle, stats = remainder_frames(used, rank, place, phases)
    digest, raw = frame_digest(frames)

    require(stats == dict(hosted_bins=27390, full=24730, gaps=0, overlaps=0), "occupancy census")
    require(dict(sorted(idle.items())) == {1: 2276, 3: 377, 7: 7, 48: 4866}, "idle remainder profile")
    require(len(frames) == 7526, "remainder count")
    require({row["replica"] for row in frames} == set(range(16)), "sixteen remainder replicas")
    require(replay["idle_remainder_profile"] == {str(k): idle[k] for k in sorted(idle)}, "replay idle profile")
    require(replay["roles"] == 69120 and replay["actual_73_axis_charts"] == 10002, "replay inventory")

    profile = Counter({int(k): v for k, v in replay["complex_profile"].items()})
    mass = sum(rank_ * count for rank_, count in profile.items())
    require(mass == 1041408 and 73 * 14336 - mass == 5120, "rank mass and deficit")
    require(profile[48] == idle[48] and profile[7] == idle[7], "idle ranks survive in the paid profile")

    witness = next(row for row in frames if (row["replica"], row["child"], row["port"]) == (0, 0, 58))
    require(witness["family"] == 282 and witness["hosted"] == 13 and witness["rank"] == 3, "witness identity")
    require(witness["orthogonal_axes"] == [16384, 32768, 65536], "witness tail")
    prefix = child_axes(phases, 58, 0)[:13]
    require(prefix == [2, 4, 81, 73, 32, 25, 128, 256, 512, 1024, 2048, 4096, 8192], "witness prefix")
    require(not set(prefix) & set(witness["orthogonal_axes"]), "witness disjoint")

    hist = read(HIST_RECEIPT)
    hist_frames = read(HIST_FRAMES)
    hist_owners = read(HIST_OWNERS)
    pinned = selected["files"]["research/gauge44-slots-t16/evidence/audit/IDLE-REMAINDER-FRAMES.json"]
    require(pinned == sha(HIST_RECEIPT) == "95f5165a10dd187000dba9e55afbc1b7dce5a315cfedfa72e4f8344471149048",
            "selected source pin of the historical receipt")
    require(hist["children"] == 2759 and hist_owners["hosted_residuals"] == 35424, "historical inventory")
    require(hist_owners["live"] == 7168 and hist_owners["deficit"] == 2560, "historical live/deficit")
    require({row["replica"] for row in hist_frames} == set(range(8)), "historical replica set")
    require(hist["rank_profile"]["48"] == 2289 and idle[48] == 4866, "rank-48 remainder mismatch")
    require(hist["uncompressed_frames_sha256"] != digest, "historical digest equals selected tails")
    require(len(hist_frames) != len(frames), "historical frame count")

    consumers_ignore_export()

    # Control: a tail that reuses one hosted prefix axis keeps the charged rank
    # and fails the disjointness test.
    bad_tail = [prefix[0]] + witness["orthogonal_axes"][1:]
    require(len(bad_tail) == witness["rank"], "mutant length")
    require(set(prefix) & set(bad_tail), "prefix reuse control")

    # Control: dropping the first selected role changes the remainder census.
    dropped, dropped_idle, dropped_stats = remainder_frames(occupy(roles[1:], rank), rank, place, phases)
    require(dropped_stats["gaps"] == 1 and dropped_stats["full"] == 24729, "dropped-role control")

    # Control: the historical receipt is not a 16-replica selected export.
    require(hist["children"] != len(frames), "historical children control")

    print(
        "PASS_SELECTED_IDLE_REMAINDER_TAILS "
        f"roles=69120 remainders=7526 full=24730 idle=1:2276,3:377,7:7,48:4866 "
        f"tails_sha256={digest} historical_children=2759 historical_replicas=8 "
        f"witness=0/0/58/282 no_new_kappa"
    )


if __name__ == "__main__":
    if sys.flags.optimize:
        raise SystemExit("FAIL: leave PYTHONOPTIMIZE unset; this checker uses explicit require()")
    main()
