#!/usr/bin/env python3
"""Integer versus F2 action of the pinned helper-star D wrap.

The 11,500-ADD candidate is unchanged. The proposed replacement is that the
306 reverse target additions implement E^{-1} on the prepared targets, so the
F2 D boundary is also the integer D boundary. That replacement is false.
"""
import gzip
import hashlib
import importlib.util
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORD = ROOT / "research/r439-bsection-stars-seed01/candidate.json.gz"
SEARCH = ROOT / "research/r439-bsection-stars-seed01/candidate_search.json"
PARENT = ROOT / "research/e8-bit-p111-tuned/tune/bitE8mut-p111-tuned.json.gz"
CHECKER = ROOT / "research/e8-bit-p111-tuned/code/xcheck_p.py"
PROFILE = {1: 1323, 2: 1342, 3: 79, 4: 44, 5: 102, 6: 11, 7: 19}
PREP, FORWARD, INJECT, REVERSE, RESTORE = 236, 306, 111, 306, 236


def need(condition, message):
    if not condition:
        raise ValueError(message)


def pairs(items):
    result = {}
    for key, value in items:
        need(key not in result, "duplicate JSON key: " + str(key))
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError("invalid JSON constant: " + value)


def load(path):
    data = Path(path).read_bytes()
    if Path(path).suffix == ".gz":
        data = gzip.decompress(data)
    return json.loads(data, object_pairs_hook=pairs, parse_constant=invalid_constant)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def d_rows(word):
    rows = [{i} for i in range(2 * word["v"] + word["R"])]
    for frame, dest, sources in word["D"]:
        need(frame == 0 and word["v"] <= dest, "D shape")
        for source in sources:
            rows[dest] ^= rows[source]
    return rows


def replay(gates, nreg, width, modulus=None, start="helpers", subtract_reverse=False, reverse_span=None):
    state = [[0] * width for _ in range(nreg)]
    if start == "helpers":
        v = (nreg - width) // 2
        need(2 * v + width == nreg, "helper start dimensions")
        for helper in range(width):
            state[2 * v + helper][helper] = 1
    elif start == "targets":
        v = width
        need(nreg >= 2 * v, "target start dimensions")
        for target in range(v):
            state[v + target][target] = 1
    else:
        raise ValueError("unknown start")
    for index, (frame, dest, sources) in enumerate(gates):
        need(frame == 0, "D gate leaves frame zero")
        acc = [0] * width
        for source in sources:
            row = state[source]
            for i in range(width):
                acc[i] += row[i]
        if subtract_reverse and reverse_span is not None and reverse_span[0] <= index < reverse_span[1]:
            acc = [-entry for entry in acc]
        current = state[dest]
        if modulus == 2:
            state[dest] = [(current[i] + acc[i]) & 1 for i in range(width)]
        else:
            state[dest] = [current[i] + acc[i] for i in range(width)]
    return state


def push_reverse(prepared, reverse_gates, v, width):
    rows = [row[:] for row in prepared]
    for frame, dest, sources in reverse_gates:
        need(frame == 0 and len(sources) == 1, "reverse shear shape")
        destination = dest - v
        source = sources[0] - v
        need(0 <= destination < v and 0 <= source < v, "reverse shear registers")
        rows[destination] = [rows[destination][i] + rows[source][i] for i in range(width)]
    return rows


def frame_paths(word):
    frames = [frozenset(frame) for frame in word["frames"]]
    paths = [[frame] for frame in word["start"]]
    for section in "DABC":
        for frame, destination, sources in word[section]:
            for register in (destination, *sources):
                if paths[register][-1] != frame:
                    need(frames[paths[register][-1]] < frames[frame], "illegal frame move")
                    paths[register].append(frame)
    for register, frame in enumerate(word["final"]):
        if paths[register][-1] != frame:
            need(frames[paths[register][-1]] < frames[frame], "illegal final move")
            paths[register].append(frame)
    return paths


def apply_scalar(gates, values, modulus=None):
    out = values[:]
    for _frame, dest, sources in gates:
        acc = sum(out[source] for source in sources)
        out[dest] = (out[dest] + acc) & 1 if modulus == 2 else out[dest] + acc
    return out


def main():
    word = load(WORD)
    search = load(SEARCH)
    parent = load(PARENT)
    v, r = word["v"], word["R"]
    need((v, r) == (111, 439), "candidate dimensions")
    need((parent["v"], parent["R"]) == (111, 439), "parent dimensions")
    section = word["D"]
    need(len(section) == PREP + FORWARD + INJECT + REVERSE + RESTORE, "D length")
    need(search["candidate_sha256"] == hashlib.sha256(canonical(word)).hexdigest(), "candidate digest")
    edges = [(step["a"], step["b"], step["gain"]) for step in search["steps"]]
    need(len(edges) == PREP and search["helper_edges"] == PREP, "edge count")

    prep = section[:PREP]
    forward = section[PREP:PREP + FORWARD]
    injection = section[PREP + FORWARD:PREP + FORWARD + INJECT]
    reverse = section[PREP + FORWARD + INJECT:PREP + FORWARD + INJECT + REVERSE]
    restore = section[-RESTORE:]
    need(all(dest >= 2 * v and len(sources) == 1 and sources[0] >= 2 * v for _f, dest, sources in prep),
         "preparation shape")
    need(all(v <= dest < 2 * v and len(sources) == 1 and v <= sources[0] < 2 * v for _f, dest, sources in forward),
         "forward shear shape")
    need(all(v <= dest < 2 * v and all(source >= 2 * v for source in sources) for _f, dest, sources in injection),
         "injection shape")
    need([(dest, sources) for _f, dest, sources in reverse] ==
         [(dest, sources) for _f, dest, sources in reversed(forward)],
         "reverse schedule is the reversed forward schedule")
    need([(dest, sources) for _f, dest, sources in restore] ==
         [(dest, sources) for _f, dest, sources in reversed(prep)],
         "helper restoration is the reversed preparation")

    centers = {}
    for center, leaf, _gain in edges:
        centers.setdefault(center, []).append(leaf)
    leaves = {leaf for group in centers.values() for leaf in group}
    unused = [helper for helper in range(r) if helper not in centers and helper not in leaves]
    need(len(centers) == 162 and len(leaves) == 236 and len(unused) == 41, "star forest sizes")
    need(not (set(centers) & leaves), "centers and leaves overlap")

    transformed = [set() for _ in range(r)]
    for _frame, dest, sources in injection:
        for source in sources:
            transformed[source - 2 * v].add(dest - v)

    def ek_column(helper):
        if helper in centers:
            return set(transformed[helper])
        for center, group in centers.items():
            if helper in group:
                return transformed[helper] ^ transformed[center]
        return set(transformed[helper])

    locus = []
    for center, group in centers.items():
        parent_center = ek_column(center)
        for leaf in group:
            for prepared in parent_center - ek_column(leaf):
                locus.append((leaf, prepared, center))
    need(len(locus) == 555, "locus count")

    nreg = 2 * v + r
    injected = replay(section[:PREP + FORWARD + INJECT], nreg, r)
    injected_f = replay(section[:PREP + FORWARD + INJECT], nreg, r, modulus=2)
    prepared = [injected[v + target][:] for target in range(v)]
    prepared_f = [injected_f[v + target][:] for target in range(v)]
    hist = Counter(prepared[target][helper] for target in range(v) for helper in range(r))
    need(set(hist) <= {0, 1, 2}, "prepared coefficients outside {0,1,2}")
    need(hist[2] == 555, "prepared double count")
    for leaf, target, _center in locus:
        need(prepared[target][leaf] == 2 and prepared_f[target][leaf] == 0, "locus prepared split")
    for helper in list(centers) + unused:
        need(all(prepared[target][helper] in (0, 1) for target in range(v)), "non-leaf prepared even part")
        need(all(prepared[target][helper] == prepared_f[target][helper] for target in range(v)),
             "non-leaf prepared equals F2")

    integer = replay(section, nreg, r)
    field = replay(section, nreg, r, modulus=2)
    need(d_rows(word) == d_rows(parent), "F2 D boundary matches PR589")
    for target in range(v):
        for helper in range(r):
            need((integer[v + target][helper] & 1) == field[v + target][helper], "endpoint parity")
    unused_max = max(integer[v + target][helper] for target in range(v) for helper in unused)
    leaf_max = max(integer[v + target][helper] for target in range(v) for helper in leaves)
    center_max = max(integer[v + target][helper] for target in range(v) for helper in centers)
    need(unused_max == 11 and leaf_max == 20 and center_max == 12, "endpoint maxima")
    need(any(integer[v + target][helper] not in (0, 1) for target in range(v) for helper in unused),
         "unused helpers already leave {0,1}")
    unrestored = [helper for helper in range(r)
                  if integer[2 * v + helper][helper] != 1
                  or any(integer[2 * v + helper][other] for other in range(r) if other != helper)]
    need(unrestored == sorted(centers), "only centers fail integer restoration")
    need(all(integer[2 * v + leaf] == [1 if i == leaf else 0 for i in range(r)] for leaf in leaves),
         "leaves restore over Z")
    need(all(field[2 * v + helper] == [1 if i == helper else 0 for i in range(r)] for helper in range(r)),
         "helpers restore over F2")

    even = [[prepared[target][helper] - prepared_f[target][helper] for helper in range(r)]
            for target in range(v)]
    image_f = push_reverse(prepared_f, reverse, v, r)
    image_e = push_reverse(even, reverse, v, r)
    for target in range(v):
        for helper in range(r):
            need(integer[v + target][helper] == image_f[target][helper] + image_e[target][helper],
                 "linear split of reverse ADD")
    need(any(image_f[target][helper] not in (0, 1) for target in range(v) for helper in unused),
         "0/1 prepared image already leaves {0,1}")
    need(max(image_f[target][helper] for target in range(v) for helper in range(r)) == 12, "0/1 image max")
    need(max(image_e[target][helper] for target in range(v) for helper in range(r)) == 14, "even image max")

    y_add = replay(section, nreg, v, start="targets")
    y_f = replay(section, nreg, v, start="targets", modulus=2)
    y_sub = replay(section, nreg, v, start="targets", subtract_reverse=True,
                   reverse_span=(PREP + FORWARD + INJECT, PREP + FORWARD + INJECT + REVERSE))
    need(all(y_f[v + target] == [1 if i == target else 0 for i in range(v)] for target in range(v)),
         "F2 target identity")
    need(any(y_add[v + target] != [1 if i == target else 0 for i in range(v)] for target in range(v)),
         "ADD reverse fails integer target identity")
    need(max(y_add[v + target][source] for target in range(v) for source in range(v)) == 106, "ADD y max")
    need(all(y_sub[v + target] == [1 if i == target else 0 for i in range(v)] for target in range(v)),
         "subtract reverse restores y over Z")

    parent_z = replay(parent["D"], nreg, r)
    parent_f = replay(parent["D"], nreg, r, modulus=2)
    need(parent_z == parent_f, "PR589 D integer equals F2")
    need(max(parent_z[v + target][helper] for target in range(v) for helper in range(r)) == 1,
         "PR589 D coefficients in {0,1}")

    dirty = [0] * nreg
    dirty[2 * v + 38] = 1
    dirty_z = apply_scalar(section, dirty)
    dirty_f = apply_scalar(section, dirty, 2)
    need(dirty_z[v + 0] == 5 and dirty_f[v + 0] == 1, "dirty leaf 38 target 0")
    need(dirty_z[2 * v + 58] == 2 and dirty_f[2 * v + 58] == 0, "dirty leaf 38 center")
    ones = [0] * nreg
    ones_f = [0] * nreg
    for target in range(v):
        ones[v + target] = 1
        ones_f[v + target] = 1
    ones_z = apply_scalar(section, ones)
    ones_field = apply_scalar(section, ones_f, 2)
    need(ones_z[v + 0] == 565 and ones_field[v + 0] == 1, "all-ones targets")
    need(max(ones_z[v + target] for target in range(v)) == 1069, "all-ones max")

    omitted = section[:PREP + FORWARD + INJECT] + restore
    omitted_y = replay(omitted, nreg, v, start="targets", modulus=2)
    need(any(omitted_y[v + target] != [1 if i == target else 0 for i in range(v)] for target in range(v)),
         "omitted reverse breaks F2 identity")
    subtract_helpers = replay(section, nreg, r, subtract_reverse=True,
                              reverse_span=(PREP + FORWARD + INJECT, PREP + FORWARD + INJECT + REVERSE))
    need(any(subtract_helpers[v + target][helper] != field[v + target][helper]
             for target in range(v) for helper in unused),
         "subtract reverse still splits unused helpers")

    spec = importlib.util.spec_from_file_location("star_owner", CHECKER)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    dimension, _labels, flow, hypotheses, conclusions, _info = checker.check(word)
    need([name for name, value in hypotheses.items() if not value] == ["H2_D_frame0_targets_from_helpers"], "H2")
    need([name for name, value in conclusions.items() if not value] == ["K_equals_D"], "K")
    profile = Counter()
    for path in frame_paths(word):
        for left, right in zip(path, path[1:]):
            profile[dimension.fdim[right] - dimension.fdim[left]] += 1
    for total in flow["totals"]:
        profile[total["rank"]] += 1
    need({rank: profile[rank] for rank in sorted(profile)} == PROFILE, "paid profile")
    need(sum(rank * count for rank, count in PROFILE.items()) == 5129, "rank mass")

    print(
        "PASS_STAR_D_INTEGER_WRAP locus=555 prepared=0,1,2 unused_max=11 "
        "leaf_max=20 y_max=106 dirty=5/1 profile=5129 no_new_kappa"
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit(subprocess.call([sys.executable, "-I", "-B", __file__, *sys.argv[1:]]))
    main()
