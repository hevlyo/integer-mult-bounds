#!/usr/bin/env python3
"""Ordered idle axes on one unhosted selected-map bin.

The selected PR1094 owner map leaves child 10, port 0 with no hosted slice.
Transposing the last two pending axes of that one list leaves every hosted
chart, route and sigma stream unchanged, and it preserves the X2 axis sets.
The pinned DATA-PHASES bytes change. The idle-remainder frame export would
change as well, and the selected replay driver never compares that export.

This is not an acceptance bug: verify_t16.py rejects a different phase file
through data/UPSTREAM-PINS.json before the semantic checks run.
"""
import gzip
import hashlib
import json
import tarfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OWNERS = ROOT / "research/complex-t16-rare-pattern-exchanges/data/OWNERS.json.gz"
PHASES = (
    ROOT
    / "research/community-k492-audit/pr622/replay/baseline558/complex-global/base/work/complex-nine-native/DATA-PHASES.json"
)
WORD = (
    ROOT
    / "research/community-k492-audit/pr622/replay/baseline558/complex-global/base/split-centres/CANONICAL-WORD.json.gz"
)
PARENT = (
    ROOT
    / "research/complex-k492-owner-repair/vendor/multicold/vendor/pr558/vendor/pr552/complex-global/vendor535/inputs/ROUND20-PARENT-TEMPLATE.json.gz"
)
ARCHIVE = ROOT / "research/complex-t16-rare-pattern-exchanges/upstream1087.tar.gz"
H, M, V, T = 9, 73, 112, 16
CHILD, PORT = 10, 0
PHASE_PIN = "c5916ff312678f12aba403847643fbbc29f643acec60bdf836fa56cd3e8251fa"
ARCHIVE_MEMBERS = {
    "code/audit_allcold.py": ROOT / "research/gauge44-slots-t16/code/audit_allcold.py",
    "code/invoice_allcold.py": ROOT / "research/gauge44-slots-t16/code/invoice_allcold.py",
    "code/assemble.py": ROOT / "research/gauge44-slots-t16/code/assemble.py",
    "t16/indep16.py": ROOT / "research/gauge44-slots-t16/t16/indep16.py",
    "verify_t16.py": ROOT / "research/gauge44-slots-t16/verify_t16.py",
}


def require(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def frame(label):
    zero = next(i for i in range(H) if not (label >> i) & 1)
    correction = label ^ (1 << zero)
    order = list(range(H))
    order[0], order[zero] = order[zero], order[0]
    head = [(1 << i) ^ (correction if (correction >> i) & 1 else 0) for i in order]
    return head + [1 << i for i in range(H, M)]


def chart(basis, pending, offset, width):
    occupied = [basis.index(value) for value in pending[offset : offset + width]]
    spectators = [j for j in range(M) if j not in occupied][: H - width]
    require(len(occupied) == width and len(set(occupied + spectators)) == H, "chart permutation")
    permutation = occupied + spectators + [j for j in range(M) if j not in occupied and j not in spectators]
    require(sorted(permutation) == list(range(M)), "chart misses an axis")
    sigma = [basis[j] for j in permutation]
    require(sigma[:width] == list(pending[offset : offset + width]), "pending-axis binding")
    return sigma


def axis_table(phases):
    table = []
    for recipe in phases["recipes"]:
        table.append([list(map(int, item["orthogonal_axes"])) for item in recipe["idle_children"]])
    return table


def sigma_stream(owners, ports, axes):
    calls = {}
    for role in owners:
        calls.setdefault((role["stage"], role["replica"]), {})[role["helper"]] = role
    order = [None] * (9 * T)
    for role in owners:
        order[role["time"]] = (role["stage"], role["replica"])
    require(all(item is not None for item in order) and len(set(order)) == len(order), "call order")
    digest = hashlib.sha256()
    distinct = set()
    per_role = {}
    for stage, replica in order:
        helpers = calls[stage, replica]
        require(set(helpers) == set(range(len(helpers))), "helper inventory")
        for helper in range(len(helpers)):
            role = helpers[helper]
            pending = axes[role["port"]][role["child"]]
            require(0 <= role["offset"] and role["offset"] + role["width"] <= len(pending), "slice inside rank")
            sigma = chart(ports[role["port"]], pending, role["offset"], role["width"])
            sigma_hash = sha256(json.dumps(sigma, separators=(",", ":")).encode())
            distinct.add(sigma_hash)
            per_role[stage, replica, helper] = sigma_hash
            digest.update(
                json.dumps([stage, replica, helper, role["family"], sigma_hash], separators=(",", ":")).encode()
                + b"\n"
            )
    return digest.hexdigest(), len(distinct), per_role


def family_groups(parent):
    place = {}
    for event in parent["execution_schedule"]:
        if event["kind"] != "idle_cover_sweep":
            continue
        for side, child in enumerate(event["child_indices"]):
            require(child not in place, "child swept twice")
            place[child] = (event["pair"], side)
    return place


def x2(place, axes):
    groups = defaultdict(list)
    for child, where in place.items():
        lengths = {len(axes[port][child]) for port in range(V)}
        require(len(lengths) == 1, "rank varies by port")
        if lengths.pop():
            groups[where].append(child)
    checks = 0
    for children in groups.values():
        for port in range(V):
            seen = set()
            for child in children:
                row = axes[port][child]
                require(len(set(row)) == len(row) and not seen & set(row), "X2 disjointness")
                seen.update(row)
                checks += 1
    return checks


def splice_one_list(raw, original, swapped):
    fragment = ",".join(map(str, original))
    replacement = ",".join(map(str, swapped))
    positions = []
    start = 0
    while True:
        found = raw.find(fragment, start)
        if found < 0:
            break
        positions.append(found)
        start = found + 1
    require(len(positions) == 2, "expected the shared port-0 list of children 8 and 10")
    edited = []
    for index in range(2):
        start = positions[index]
        edited.append(raw[:start] + replacement + raw[start + len(fragment) :])
    return edited


def changed_cells(before, after):
    cells = []
    for port in range(len(before)):
        for child in range(len(before[port])):
            if before[port][child] != after[port][child]:
                cells.append((port, child))
    return cells


def main():
    phase_bytes = PHASES.read_bytes()
    require(sha256(phase_bytes) == PHASE_PIN, "DATA-PHASES pin")
    phases = json.loads(phase_bytes)
    owners = json.loads(gzip.decompress(OWNERS.read_bytes()))
    word = json.loads(gzip.decompress(WORD.read_bytes()))
    parent = json.loads(gzip.decompress(PARENT.read_bytes()))
    require(len(owners) == 69120, "selected role count")
    require(word["ports"] and len(word["ports"]) == V, "port labels")
    require(parent["exact_data_phase_recipe_sha256"] == PHASE_PIN, "parent phase binding")
    ports = [frame(label) for label in word["ports"]]
    axes = axis_table(phases)
    require(len(axes) == V and len(axes[PORT][CHILD]) == 48, "witness rank")
    left, right = axes[PORT][CHILD][-2:]
    require(left != right, "witness axes must differ")
    swapped = axes[PORT][CHILD][:-2] + [right, left]
    require(set(swapped) == set(axes[PORT][CHILD]) and swapped != axes[PORT][CHILD], "order-only transposition")

    unhosted = [
        port
        for port in range(V)
        if not any(role["child"] == CHILD and role["port"] == port for role in owners)
    ]
    require(unhosted == list(range(21)), "child 10 unhosted ports")
    hosted_same_numbers = [
        (port, child)
        for port in range(V)
        for child in range(len(axes[port]))
        if (port, child) != (PORT, CHILD) and axes[port][child] == axes[PORT][CHILD]
    ]
    require(hosted_same_numbers == [(PORT, 8)], "only child 8 shares this port-0 list")

    baseline_stream, baseline_charts, baseline_roles = sigma_stream(owners, ports, axes)
    place = family_groups(parent)
    require(place[CHILD] == (3, 1) and place[8] == (3, 0), "pair-3 sides")
    require(x2(place, axes) == 2016, "published X2 coverage")

    mutated = [[row[:] for row in port_rows] for port_rows in axes]
    mutated[PORT][CHILD] = swapped
    witness_stream, witness_charts, witness_roles = sigma_stream(owners, ports, mutated)
    require(witness_stream == baseline_stream and witness_roles == baseline_roles, "hosted charts moved")
    require(witness_charts == baseline_charts, "chart census")
    require(x2(place, mutated) == 2016, "X2 rejected an order change")
    block = [[row[:] for row in port_rows] for port_rows in axes]
    for port in unhosted:
        row = block[port][CHILD]
        require(row[-2] != row[-1], "unhosted terminal axes coincide")
        block[port][CHILD] = row[:-2] + [row[-1], row[-2]]
    block_stream, block_charts, block_roles = sigma_stream(owners, ports, block)
    require(block_stream == baseline_stream and block_roles == baseline_roles and block_charts == baseline_charts, "unhosted block moved a chart")
    require(x2(place, block) == 2016, "X2 rejected the unhosted block")

    hosted = [[row[:] for row in port_rows] for port_rows in axes]
    hosted[PORT][8] = hosted[PORT][8][:-2] + [right, left]
    hosted_stream, _, hosted_roles = sigma_stream(owners, ports, hosted)
    changed = [key for key, value in hosted_roles.items() if baseline_roles[key] != value]
    located = {(role["stage"], role["replica"], role["helper"]): (role["child"], role["port"]) for role in owners}
    require(hosted_stream != baseline_stream and changed, "hosted control did not move a chart")
    require(all(located[key] == (8, PORT) for key in changed), "control touched another child")
    require(x2(place, hosted) == 2016, "X2 saw an order change on a hosted child")

    phase_text = phase_bytes.decode()
    edits = splice_one_list(phase_text, axes[PORT][CHILD], swapped)
    pinned_edit = None
    for edit in edits:
        parsed = axis_table(json.loads(edit))
        cells = changed_cells(axes, parsed)
        if cells == [(PORT, CHILD)]:
            pinned_edit = edit
    require(pinned_edit is not None, "byte edit was not confined to child 10, port 0")
    require(sha256(pinned_edit.encode()) != PHASE_PIN, "phase pin ignored the order change")

    tails_before = [axes[PORT][CHILD][:] for _ in range(T)]
    tails_after = [swapped[:] for _ in range(T)]
    require(tails_before != tails_after, "idle tails identical")
    example_family = 0 * 896 + (2 * 3 + 1) * V + PORT

    with tarfile.open(ARCHIVE) as archive:
        pins = json.loads(archive.extractfile("data/UPSTREAM-PINS.json").read())
        require(pins[
            "research/community-k492-audit/pr622/replay/baseline558/complex-global/base/work/complex-nine-native/DATA-PHASES.json"
        ] == PHASE_PIN, "selected replay pin")
        for member, path in ARCHIVE_MEMBERS.items():
            require(archive.extractfile(member).read() == path.read_bytes(), "upstream verifier drifted: " + member)
    for path in (
        ARCHIVE_MEMBERS["verify_t16.py"],
        ARCHIVE_MEMBERS["code/invoice_allcold.py"],
        ARCHIVE_MEMBERS["code/assemble.py"],
        ROOT / "research/complex-t16-rare-pattern-exchanges/verify.py",
    ):
        text = path.read_text()
        require("IDLE-REMAINDER-FRAMES" not in text and "uncompressed_frames_sha256" not in text, "driver compares frame export: " + path.name)
    audit = ARCHIVE_MEMBERS["code/audit_allcold.py"].read_text()
    indep = ARCHIVE_MEMBERS["t16/indep16.py"].read_text()
    require("IDLE-REMAINDER-FRAMES" in audit and "assert len(tail)==z['rank']" in audit, "frame export shape")
    require("pending[offset:offset + width]" in indep, "independent checker slice")
    require("pend[off:off+w]" in audit, "controller checker slice")
    require("UPSTREAM-PINS.json" in ARCHIVE_MEMBERS["verify_t16.py"].read_text(), "pin check missing")

    receipt = {
        "status": "PASS_UNHOSTED_IDLE_AXIS_ORDER",
        "roles": len(owners),
        "child": CHILD,
        "port": PORT,
        "pair_side": [3, 1],
        "unhosted_child10_ports": unhosted,
        "swapped_indices": [46, 47],
        "swapped_axes": [left, right],
        "example_replica0_family": example_family,
        "byte_edit_port": PORT,
        "byte_edit_idle_rows": T,
        "block_idle_rows": T * len(unhosted),
        "sigma_stream_sha256": baseline_stream,
        "distinct_charts": baseline_charts,
        "x2_checks": 2016,
        "hosted_control_child": 8,
        "hosted_control_roles_changed": len(changed),
        "phase_sha256": PHASE_PIN,
        "edited_phase_sha256": sha256(pinned_edit.encode()),
        "scope": "Finite selected owner map and pinned phase file. No new kappa and no cold replay.",
    }
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
