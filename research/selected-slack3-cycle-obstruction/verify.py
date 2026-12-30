#!/usr/bin/env python3
"""Window obstruction for slack-3 three-bin cycles on the selected owner map.

Reads the pinned PR1094 PLAN and OWNERS files. Does not modify the selected
record, supplier, controller or invoice.
"""

import gzip
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / "research/complex-t16-rare-pattern-exchanges/data/PLAN.json"
OWNERS = ROOT / "research/complex-t16-rare-pattern-exchanges/data/OWNERS.json.gz"
ANCHORS = ((3, 4), (3, 9))
EXPECTED_CAPACITY = {
    ((3, 4), (0, 4), (1, 7)): 2039193,
    ((3, 4), (1, 4), (1, 7)): 857675,
    ((3, 4), (0, 8), (1, 7)): 6622759,
    ((3, 4), (3, 4), (1, 7)): 141752,
    ((3, 4), (1, 7), (0, 7)): 1628263,
    ((3, 4), (1, 7), (3, 4)): 141752,
    ((3, 4), (1, 7), (1, 7)): 0,
}
EXPECTED_PATTERN_COUNTS = {
    "improve": 7,
    "worsen": 6,
    "neutral": 26,
    "infeasible": 161,
    "incomparable": 0,
}


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def load():
    plan = json.loads(PLAN.read_text())
    with gzip.open(OWNERS, "rt") as handle:
        owners = json.load(handle)
    capmap = {}
    windows = {}
    for key, (cap, times) in plan["windows"].items():
        replica, child = map(int, key.split(","))
        windows[(replica, child)] = set(times)
        for port in range(112):
            capmap[(replica, child, port)] = cap
    used = defaultdict(int)
    for role in owners:
        used[(role["owner_replica"], role["child"], role["port"])] += role["width"]
    count = len(owners)
    slack = [0] * count
    width = [0] * count
    bins = [None] * count
    moment = [0] * count
    stage = [0] * count
    replica = [0] * count
    groups = defaultdict(list)
    slack3_bins = set()
    slack3_window_max = -1
    for index, role in enumerate(owners):
        bin_id = (role["owner_replica"], role["child"], role["port"])
        slack[index] = capmap[bin_id] - used[bin_id]
        require(slack[index] >= 0, "overfull selected bin")
        width[index] = role["width"]
        bins[index] = bin_id
        moment[index] = role["time"]
        stage[index] = role["stage"]
        replica[index] = role["replica"]
        require(moment[index] in windows[(bin_id[0], bin_id[1])], "selected role outside its window")
        groups[(slack[index], width[index])].append(index)
        if slack[index] == 3:
            slack3_bins.add(bin_id)
            slack3_window_max = max(slack3_window_max, max(windows[(bin_id[0], bin_id[1])]))
    return {
        "windows": windows,
        "slack": slack,
        "width": width,
        "groups": groups,
        "bins": bins,
        "time": moment,
        "stage": stage,
        "replica": replica,
        "roles": count,
        "slack3_bins": slack3_bins,
        "slack3_window_max": slack3_window_max,
        "owners": owners,
    }


def sign(old, new):
    """Return improve, worsen, neutral, incomparable, or infeasible."""
    if any(value < 0 for value in new) or sum(old) != sum(new):
        return "infeasible"
    old_sorted = tuple(sorted(old, reverse=True))
    new_sorted = tuple(sorted(new, reverse=True))
    if old_sorted == new_sorted:
        return "neutral"

    def majorizes(left, right):
        return left[0] >= right[0] and left[0] + left[1] >= right[0] + right[1]

    if majorizes(new_sorted, old_sorted):
        return "improve"
    if majorizes(old_sorted, new_sorted):
        return "worsen"
    return "incomparable"


def classify(groups):
    classes = [key for key in groups if key[0] != 7]
    counts = {name: 0 for name in EXPECTED_PATTERN_COUNTS}
    improving = []
    for anchor in ANCHORS:
        for second in classes:
            for third in classes:
                old = (anchor[0], second[0], third[0])
                new = (
                    anchor[0] + anchor[1] - third[1],
                    second[0] + second[1] - anchor[1],
                    third[0] + third[1] - second[1],
                )
                kind = sign(old, new)
                counts[kind] += 1
                if kind == "improve":
                    improving.append((anchor, second, third, old, new))
    return counts, improving


def cycle_legal(data, first, second, third, windows=None):
    windows = data["windows"] if windows is None else windows
    bins = data["bins"]
    moment = data["time"]
    first_bin, second_bin, third_bin = bins[first], bins[second], bins[third]
    return (
        moment[first] in windows[(second_bin[0], second_bin[1])]
        and moment[second] in windows[(third_bin[0], third_bin[1])]
        and moment[third] in windows[(first_bin[0], first_bin[1])]
    )


def census(data, patterns, windows=None):
    windows = data["windows"] if windows is None else windows
    groups = data["groups"]
    bins = data["bins"]
    stage = data["stage"]
    replica = data["replica"]
    capacity = 0
    window = 0
    same_call = 0
    per_pattern = {}
    for anchor, second, third, _old, _new in patterns:
        key = (anchor, second, third)
        local_capacity = 0
        local_window = 0
        for first_index in groups[anchor]:
            first_bin = bins[first_index]
            first_call = (stage[first_index], replica[first_index])
            for second_index in groups[second]:
                second_bin = bins[second_index]
                if second_bin == first_bin:
                    continue
                second_call = (stage[second_index], replica[second_index])
                for third_index in groups[third]:
                    third_bin = bins[third_index]
                    if third_bin == first_bin or third_bin == second_bin:
                        continue
                    local_capacity += 1
                    if first_call == second_call == (stage[third_index], replica[third_index]):
                        same_call += 1
                    if cycle_legal(data, first_index, second_index, third_index, windows):
                        local_window += 1
        per_pattern[key] = {"capacity": local_capacity, "window": local_window}
        capacity += local_capacity
        window += local_window
    return {
        "capacity": capacity,
        "window": window,
        "same_call": same_call,
        "per_pattern": per_pattern,
    }


def pivot_index(data):
    pivot = data["groups"][(1, 7)]
    require(len(pivot) == 1, "unique (1,7) role moved")
    return pivot[0]


def constant_block(data):
    """The unique (1,7) time is outside every occupied slack-3 window."""
    pivot = pivot_index(data)
    pivot_time = data["time"][pivot]
    accepting = []
    for bin_id in data["slack3_bins"]:
        if pivot_time in data["windows"][(bin_id[0], bin_id[1])]:
            accepting.append(bin_id)
    return {
        "pivot": pivot,
        "pivot_time": pivot_time,
        "pivot_role": {
            "stage": data["stage"][pivot],
            "replica": data["replica"][pivot],
            "helper": data["owners"][pivot]["helper"],
            "bin": list(data["bins"][pivot]),
        },
        "slack3_bins": len(data["slack3_bins"]),
        "slack3_window_max": data["slack3_window_max"],
        "accepting": accepting,
    }


def synthetic_window_hits(data):
    """Open the three landing windows of one pattern-5 triple and expect a hit."""
    windows = {key: set(value) for key, value in data["windows"].items()}
    groups = data["groups"]
    bins = data["bins"]
    moment = data["time"]
    first = groups[(3, 4)][0]
    second = pivot_index(data)
    third = None
    for candidate in groups[(0, 7)]:
        if bins[candidate] != bins[first] and bins[candidate] != bins[second]:
            third = candidate
            break
    require(third is not None, "no distinct (0,7) role for the repair control")
    windows[(bins[second][0], bins[second][1])].add(moment[first])
    windows[(bins[third][0], bins[third][1])].add(moment[second])
    windows[(bins[first][0], bins[first][1])].add(moment[third])
    hits = 0
    for first_index in groups[(3, 4)]:
        if bins[first_index] == bins[second]:
            continue
        for third_index in groups[(0, 7)]:
            if bins[third_index] in (bins[first_index], bins[second]):
                continue
            if cycle_legal(data, first_index, second, third_index, windows):
                hits += 1
    return hits


def mutated_window_rejected(data):
    windows = {key: set(value) for key, value in data["windows"].items()}
    pivot = pivot_index(data)
    bin_id = data["bins"][pivot]
    windows[(bin_id[0], bin_id[1])].discard(data["time"][pivot])
    return data["time"][pivot] not in windows[(bin_id[0], bin_id[1])]


def main():
    require(sign((3, 0, 1), (0, 0, 4)) == "improve", "rank-4 sign control")
    require(sign((0, 0, 4), (3, 0, 1)) == "worsen", "reverse rank-4 sign control")
    require(sign((4, 1, 1), (3, 3, 0)) == "incomparable", "nonuniform sign control")
    require(sign((1, 1, 1), (3, 0, -1)) == "infeasible", "negative-slack sign control")
    data = load()
    require(data["roles"] == 69120, "role count")
    require(len(data["groups"][(3, 4)]) == 377, "slack-3 width-4 count")
    require(len(data["groups"][(3, 9)]) == 377, "slack-3 width-9 count")
    require(len(data["groups"][(1, 7)]) == 1, "unique (1,7) count")
    counts, improving = classify(data["groups"])
    require(counts == EXPECTED_PATTERN_COUNTS, "pattern partition drifted: " + str(counts))
    require(2 * 10 * 10 == sum(counts.values()), "slack-3 pattern total")
    require(
        all((1, 7) in (row[0], row[1], row[2]) for row in improving),
        "an improving slack-3 pattern avoided the unique (1,7) class",
    )
    block = constant_block(data)
    require(block["pivot_time"] == 71, "pivot time drifted")
    require(block["slack3_bins"] == 377, "slack-3 bin count")
    require(block["slack3_window_max"] == 15, "slack-3 window maximum drifted")
    require(block["accepting"] == [], "a slack-3 window accepted the unique (1,7) time")
    result = census(data, improving)
    observed = {key: value["capacity"] for key, value in result["per_pattern"].items()}
    require(observed == EXPECTED_CAPACITY, "capacity counts drifted: " + str(observed))
    require(result["capacity"] == 11431394, "capacity total drifted")
    require(result["window"] == 0, "a uniformly improving cycle passed every window")
    require(result["same_call"] == 0, "same-call improving cycle appeared")
    require(
        all(value["window"] == 0 for value in result["per_pattern"].values()),
        "a pattern became window-legal",
    )
    synthetic = synthetic_window_hits(data)
    require(synthetic == 3724, "synthetic window control drifted: " + str(synthetic))
    require(mutated_window_rejected(data), "window mutation control failed")
    print(
        "PASS_SELECTED_SLACK3_CYCLE_OBSTRUCTION "
        f"improving_patterns=7 capacity={result['capacity']} window=0 "
        f"same_call=0 pivot_time=71 slack3_window_max=15 "
        f"synthetic_window_hits={synthetic} roles=69120 no_new_kappa"
    )


if __name__ == "__main__":
    main()
