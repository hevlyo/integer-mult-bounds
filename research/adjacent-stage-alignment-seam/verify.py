#!/usr/bin/env python3
"""Exact seam law for the two event-adjacent stage pairs.

The selected T16 geometry reads one pinned phase table and one pinned
30-event parent schedule. Stages 0 and 1 are consecutive local sweeps on
pair 0, and stages 7 and 8 are consecutive local sweeps on pair 3. This
checker proves that the recorded entry/exit masks do not cancel on either
seam, and that the selected owner windows admit no helper on the waiting
replica's active pair during the global gap.

Standard library only. Proof checks are explicit; they do not use assert.
No new kappa, supplier, or cold replay is claimed.
"""
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PHASES = ROOT / (
    "research/community-k492-audit/pr622/replay/baseline558/"
    "complex-global/base/work/complex-nine-native/DATA-PHASES.json"
)
TEMPLATE = ROOT / (
    "research/complex-k492-owner-repair/vendor/multicold/vendor/pr558/"
    "vendor/pr552/complex-global/vendor535/inputs/ROUND20-PARENT-TEMPLATE.json.gz"
)
PLAN = ROOT / "research/complex-t16-rare-pattern-exchanges/data/PLAN.json"
OWNERS = ROOT / "research/complex-t16-rare-pattern-exchanges/data/OWNERS.json.gz"
AUDIT = ROOT / "research/t16-owner-audit-seed67/verify.py"
AUDIT_SOURCES = ROOT / "research/t16-owner-audit-seed67/SOURCES.json"
MASKS = ("entry_X", "entry_Y", "exit_X", "exit_Y")
SEAMS = ((0, 1), (7, 8))


class Reject(Exception):
    pass


def require(ok, message):
    if not ok:
        raise Reject(message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path):
    raw = path.read_bytes()
    if path.suffix == ".gz":
        raw = gzip.decompress(raw)
    return json.loads(raw)


def least_unset_bit(q):
    k = 0
    while (q >> k) & 1:
        k += 1
        require(k < 73, "no unset bit below the phase width")
    return 1 << k


def check_alignment(recipes):
    """Closed form, support separation, and nonzero seam masks."""
    require(len(recipes) == 112, "port count")
    weights = Counter()
    constants = Counter()
    seam_pop = {0: Counter(), 7: Counter()}
    nonzero_fields = 0
    for index, recipe in enumerate(recipes):
        q = recipe["q"]
        require(recipe["terminal_Y_translation"] == q, f"port {index} terminal")
        require(q.bit_count() in (3, 7), f"port {index} weight")
        require(1 <= q.bit_length() <= 9, f"port {index} bit length")
        weights[q.bit_count()] += 1
        alignment = recipe["stage_alignment"]
        require(len(alignment) == 9, f"port {index} stages")
        c = least_unset_bit(q)
        k = c.bit_length() - 1
        require(k <= 8, f"port {index} unset bit")
        constants[c] += 1
        entry = q ^ c
        require(entry.bit_count() == q.bit_count() + 1, f"port {index} entry weight")
        require(entry.bit_length() <= 9, f"port {index} entry length")
        # entry differs from q by one previously clear bit, so bit 0 of
        # entry is set: either that bit was the unset bit, or it was already set.
        require(entry & 1 == 1, f"port {index} entry parity")
        stage0 = alignment[0]
        require(all(stage0[name] == 0 for name in MASKS), f"port {index} stage 0")
        for stage in range(1, 9):
            row = alignment[stage]
            require(row["entry_X"] == row["entry_Y"] == entry, f"port {index} entry {stage}")
            # (entry XOR 1) is even, so a shift by 8*stage starts at bit 9 or higher.
            high = (entry ^ 1) << (8 * stage)
            require(high == 0 or (high & ((1 << 9) - 1)) == 0, f"port {index} shift {stage}")
            exit_mask = c ^ high
            require(row["exit_X"] == row["exit_Y"] == exit_mask, f"port {index} exit {stage}")
            require((exit_mask & entry).bit_count() == 1, f"port {index} overlap {stage}")
            require((exit_mask & entry) == c, f"port {index} overlap bit {stage}")
            seam = exit_mask ^ entry
            require(seam & ((1 << 9) - 1) == q, f"port {index} seam low {stage}")
            require(seam != 0, f"port {index} seam {stage}")
            for name in MASKS:
                nonzero_fields += bool(row[name])
        seam0 = entry
        require(seam0 != 0, f"port {index} seam 0")
        seam_pop[0][seam0.bit_count()] += 1
        exit7 = c ^ ((entry ^ 1) << 56)
        seam7 = exit7 ^ alignment[8]["entry_X"]
        require(seam7 != 0, f"port {index} seam 7")
        seam_pop[7][seam7.bit_count()] += 1
    require(weights == Counter({3: 77, 7: 35}), "weight census")
    require(constants == Counter({1: 60, 2: 26, 4: 12, 8: 5, 16: 4, 32: 3, 64: 2}), "constant census")
    require(seam_pop[0] == Counter({4: 77, 8: 35}), "seam 0 popcounts")
    require(seam_pop[7] == Counter({6: 77, 14: 35}), "seam 7 popcounts")
    require(nonzero_fields == 112 * 8 * 4 == 3584, "nonzero field count")
    return dict(ports=112, nonzero_fields=nonzero_fields, seam_popcounts={0: dict(seam_pop[0]), 7: dict(seam_pop[7])})


def stage_blocks(events):
    blocks, stage = defaultdict(list), None
    for index, event in enumerate(events):
        if event["kind"] == "local_cover_sweep":
            require(stage is None or event["stage"] == stage + 1, "stage order")
            stage = event["stage"]
        require(stage is not None, "event before first local sweep")
        blocks[stage].append((index, event))
    require(sorted(blocks) == list(range(9)), "nine stage blocks")
    return blocks


def adjacent_local_sweeps(events):
    local = [(index, event["stage"]) for index, event in enumerate(events) if event["kind"] == "local_cover_sweep"]
    return [(local[i], local[i + 1]) for i in range(len(local) - 1) if local[i + 1][0] == local[i][0] + 1]


def check_schedule(template):
    events = template["execution_schedule"][:30]
    require(len(template["execution_schedule"]) >= 30, "parent schedule")
    recipe = [event for event in template["recipe"] if event["kind"] == "local"]
    expected = [
        (0, 0, False), (1, 0, True), (2, 0, False), (3, 1, True), (4, 1, False),
        (5, 2, True), (6, 2, False), (7, 3, True), (8, 3, False),
    ]
    require([(event["stage"], event["pair"], event["reverse"]) for event in recipe] == expected, "local recipe")
    pairs = {event["stage"]: event["pair"] for event in recipe}
    blocks = stage_blocks(events)
    adjacent = adjacent_local_sweeps(events)
    require(
        [(a[1], b[1]) for a, b in adjacent] == [(0, 1), (7, 8)],
        "adjacent local sweeps",
    )
    for stage in (0, 7):
        require([event["kind"] for _, event in blocks[stage]] == ["local_cover_sweep"], f"stage {stage} block")
    for left, right in SEAMS:
        require(pairs[left] == pairs[right], "seam pair")
    return blocks, pairs


def child_places(template):
    place = {}
    for event in template["execution_schedule"][:30]:
        if event["kind"] != "idle_cover_sweep":
            continue
        for side, child in enumerate(event["child_indices"]):
            require(child not in place, "child swept twice")
            place[child] = (event["pair"], side)
    require(len(place) == 20, "idle children")
    return place


def positive_children(phases, place):
    rank = {}
    for recipe in phases["recipes"]:
        children = recipe["idle_children"]
        require(len(children) == len(place), "phase children")
        for child, item in enumerate(children):
            rank.setdefault(child, set()).add(len(item["orthogonal_axes"]))
    positive = {}
    for child, sizes in rank.items():
        require(len(sizes) == 1, "rank varies by port")
        size = sizes.pop()
        if size:
            positive[child] = size
    require(set(positive) <= set(place), "positive children")
    return positive


def rebuild_windows(blocks, order, pairs, place, positive):
    pos = 0
    callpos, last, span = {}, {}, {}
    seen = defaultdict(list)
    for stage, replica in order:
        for index, event in blocks[stage]:
            seen[replica].append(index)
            kind = event["kind"]
            if kind == "local_cover_sweep":
                callpos[stage, replica] = pos
                last[replica, pairs[stage]] = pos
            elif kind == "bridge":
                last[replica, event["src"]] = last[replica, event["dst"]] = pos
            elif kind == "idle_cover_sweep":
                for child in event["child_indices"]:
                    if child in positive:
                        span[replica, child] = (last.get((replica, event["pair"]), -1), pos)
            pos += 1
    require(all(indexes == list(range(30)) for indexes in seen.values()), "per-replica projection")
    require(len(span) == 16 * len(positive) == 288, "window inventory")
    return callpos, span, pos


def check_gaps(order, callpos, span, place, positive, pairs, roles):
    by_call = defaultdict(list)
    for role in roles:
        by_call[role["stage"], role["replica"]].append(role)
    located = defaultdict(dict)
    for index, call in enumerate(order):
        located[call[1]][call[0]] = index
    gap_calls = 0
    hosted = 0
    for left, right in SEAMS:
        active = pairs[left]
        children = [child for child, (pair, _side) in place.items() if pair == active and child in positive]
        require(children, "active-pair children")
        for replica in range(16):
            require(list(located[replica]) == list(range(9)), "replica stages")
            start, stop = located[replica][left], located[replica][right]
            require(start < stop, "stage order in the plan")
            gap = order[start + 1:stop]
            gap_calls += len(gap)
            require(all(call[1] != replica for call in gap), "same replica intervenes")
            for call in gap:
                position = callpos[call]
                for child in children:
                    lo, hi = span[replica, child]
                    require(not (lo < position < hi), "gap call inside the waiting window")
                for role in by_call[call]:
                    require(role["child"] in place, "role child")
                    if role["owner_replica"] == replica and place[role["child"]][0] == active:
                        hosted += 1
            for stage in (left, right):
                position = callpos[stage, replica]
                for child in children:
                    lo, hi = span[replica, child]
                    require(not (lo < position < hi), "seam call inside its own active-pair window")
    require(hosted == 0, "published role on a waiting active pair")
    return dict(gap_occurrences=gap_calls, hosted_on_waiting_pair=hosted, windows=len(span))


def check_bindings(template_hash, phases_hash):
    audit = AUDIT.read_text()
    require(
        "TEMPLATE = 'research/complex-k492-owner-repair/vendor/multicold/vendor/pr558/vendor/pr552/complex-global/vendor535/inputs/ROUND20-PARENT-TEMPLATE.json.gz'"
        in audit,
        "audit template path",
    )
    require(
        "PHASES = 'research/community-k492-audit/pr622/replay/baseline558/complex-global/base/work/complex-nine-native/DATA-PHASES.json'"
        in audit,
        "audit phase path",
    )
    pins = json.loads(AUDIT_SOURCES.read_text())["inputs"]
    require(pins["template_sha256"] == template_hash, "template hash pin")
    require(pins["data_phases_sha256"] == phases_hash, "phase hash pin")
    require(pins["template"].endswith("ROUND20-PARENT-TEMPLATE.json.gz"), "template pin path")
    require(pins["data_phases"].endswith("DATA-PHASES.json"), "phase pin path")


def expect_reject(label, function):
    try:
        function()
    except Reject as exc:
        require(str(exc), label)
        return str(exc)
    raise Reject("control accepted a bad fixture: " + label)


def require_adjacent_seams(events):
    found = [(left[1], right[1]) for left, right in adjacent_local_sweeps(events)]
    require(found == [(0, 1), (7, 8)], "adjacent local sweeps")


def controls(phases, events):
    recipes = json.loads(json.dumps(phases["recipes"]))
    recipes[0]["stage_alignment"][1]["exit_X"] ^= 1
    flipped = expect_reject("flipped exit", lambda: check_alignment(recipes))
    cancelled = json.loads(json.dumps(phases["recipes"]))
    for name in MASKS:
        cancelled[0]["stage_alignment"][1][name] = 0
    identity = expect_reject("zeroed entry", lambda: check_alignment(cancelled))
    extra = list(events)
    extra.insert(1, {"kind": "local_cover_sweep", "stage": 9})
    third = expect_reject("extra adjacent sweep", lambda: require_adjacent_seams(extra))
    require("exit" in flipped and "entry" in identity and "adjacent" in third, "control messages")
    return dict(flipped_exit=flipped, zeroed_entry=identity, extra_adjacent_sweep=third)


def main():
    phases_hash = sha256(PHASES)
    template_hash = sha256(TEMPLATE)
    check_bindings(template_hash, phases_hash)
    phases = load_json(PHASES)
    template = load_json(TEMPLATE)
    require(phases["nonzero_stage_alignment_translations"] == 3584, "published nonzero count")
    alignment = check_alignment(phases["recipes"])
    blocks, pairs = check_schedule(template)
    place = child_places(template)
    positive = positive_children(phases, place)
    plan = load_json(PLAN)
    order = [tuple(item) for item in plan["order"]]
    require(len(order) == 144 and len(set(order)) == 144, "call inventory")
    require(
        all(order[2 * i + 1] == (order[2 * i][0], order[2 * i][1] + 8) and order[2 * i][1] < 8
            for i in range(72)),
        "two-group interleave",
    )
    callpos, span, positions = rebuild_windows(blocks, order, pairs, place, positive)
    roles = load_json(OWNERS)
    require(len(roles) == 69120, "role count")
    gaps = check_gaps(order, callpos, span, place, positive, pairs, roles)
    control_report = controls(phases, template["execution_schedule"][:30])
    witness = phases["recipes"][0]
    q = witness["q"]
    c = least_unset_bit(q)
    receipt = dict(
        status="PASS_ADJACENT_STAGE_ALIGNMENT_SEAM",
        ports=alignment["ports"],
        nonzero_fields=alignment["nonzero_fields"],
        seam_popcounts=alignment["seam_popcounts"],
        positions=positions,
        windows=gaps["windows"],
        gap_occurrences=gaps["gap_occurrences"],
        hosted_on_waiting_pair=gaps["hosted_on_waiting_pair"],
        port0=dict(q=q, least_unset_bit=c, stage1_entry=q ^ c, stage1_exit=witness["stage_alignment"][1]["exit_X"]),
        controls=3,
        phases_sha256=phases_hash,
        template_sha256=template_hash,
        kappa_change=None,
    )
    require(receipt["port0"] == dict(q=11, least_unset_bit=4, stage1_entry=15, stage1_exit=3588), "port 0 witness")
    require("adjacent" in control_report["extra_adjacent_sweep"], "synthetic seam rejected")
    print(json.dumps(receipt, sort_keys=True))
    print(receipt["status"])


if __name__ == "__main__":
    try:
        main()
    except Reject as exc:
        raise SystemExit("FAIL_ADJACENT_STAGE_ALIGNMENT_SEAM: " + str(exc))
