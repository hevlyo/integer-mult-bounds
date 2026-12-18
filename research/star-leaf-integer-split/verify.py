#!/usr/bin/env python3
"""Integer versus F2 coefficients of one restored helper star.

The pinned 11,500-ADD candidate is unchanged. This checks a proposed
replacement for the false H2/K flags: that the star's F2 boundary is also
its integer coefficient boundary. The replacement is false.
"""
import gzip
import hashlib
import importlib.util
import json
import subprocess
import sys
from collections import Counter, OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORD = ROOT / "research/r439-bsection-stars-seed01/candidate.json.gz"
SEARCH = ROOT / "research/r439-bsection-stars-seed01/candidate_search.json"
CHECKER = ROOT / "research/e8-bit-p111-tuned/code/xcheck_p.py"
PROFILE = {1: 1323, 2: 1342, 3: 79, 4: 44, 5: 102, 6: 11, 7: 19}
WITNESS = 58
LEAVES = (38, 100)
BASIS = (58, 38, 100)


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


def replay(gates, basis, modulus=None, skip=(), subtract=()):
    """Coefficient rows of the named helper inputs. Other inputs stay zero."""
    width = len(basis)
    index = {helper: i for i, helper in enumerate(basis)}
    state = {}

    def row(register):
        if register not in state:
            helper = register - 2 * v
            state[register] = [1 if index.get(helper) == i else 0 for i in range(width)]
        return state[register]

    for number, (frame, destination, sources) in enumerate(gates):
        if number in skip:
            continue
        need(frame == 0, "isolated gate leaves frame zero")
        acc = [0] * width
        for source in sources:
            values = row(source)
            for i in range(width):
                acc[i] += values[i]
        if number in subtract:
            acc = [-entry for entry in acc]
        current = row(destination)[:]
        if modulus == 2:
            state[destination] = [(current[i] + acc[i]) & 1 for i in range(width)]
        else:
            state[destination] = [current[i] + acc[i] for i in range(width)]
    return state


def lookup(state, register, basis):
    if register in state:
        return tuple(state[register])
    helper = register - 2 * v
    if helper in basis:
        return tuple(1 if helper == name else 0 for name in basis)
    return tuple(0 for _ in basis)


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


def main():
    word = load(WORD)
    search = load(SEARCH)
    global v
    v, r = word["v"], word["R"]
    need((v, r) == (111, 439), "candidate dimensions")
    section = word["D"]
    edges = [(step["a"], step["b"], step["gain"]) for step in search["steps"]]
    need(len(edges) == 236 and search["helper_edges"] == 236, "edge count")
    need(search["candidate_sha256"] == hashlib.sha256(canonical(word)).hexdigest(), "candidate digest")
    for i, (center, leaf, _gain) in enumerate(edges):
        frame, destination, sources = section[i]
        need(frame == 0 and destination == 2 * v + center and sources == [2 * v + leaf], "prep gate")
        frame, destination, sources = section[-236 + i]
        tail = edges[-1 - i]
        need(destination == 2 * v + tail[0] and sources == [2 * v + tail[1]], "restore gate")
    injection = section[542:653]
    need(len(injection) == v, "injection block")
    columns = [set() for _ in range(r)]
    for frame, destination, sources in injection:
        need(frame == 0 and v <= destination < 2 * v, "injection shape")
        for source in sources:
            need(source >= 2 * v, "injection source")
            columns[source - 2 * v].add(destination - v)

    centers = OrderedDict()
    gains = {}
    for center, leaf, gain in edges:
        centers.setdefault(center, []).append(leaf)
        gains[(center, leaf)] = gain
    need(len(centers) == 162, "component count")
    need(sum(len(leaves) == 2 for leaves in centers.values()) == 74, "two-leaf count")
    need(sum(len(leaves) == 1 for leaves in centers.values()) == 88, "one-leaf count")
    need(WITNESS in centers and tuple(centers[WITNESS]) == LEAVES, "witness star")

    def parent(helper):
        if helper in centers:
            return set(columns[helper])
        for center, leaves in centers.items():
            if helper in leaves:
                return columns[helper] ^ columns[center]
        raise ValueError("helper outside the star forest")

    locus_total = 0
    for center, leaves in centers.items():
        parent_center = parent(center)
        parent_leaves = {leaf: parent(leaf) for leaf in leaves}
        basis = (center, *leaves)
        transformed = {center: set(parent_center)}
        for leaf in leaves:
            transformed[leaf] = parent_leaves[leaf] ^ parent_center
            recorded = gains[(center, leaf)]
            intersection = len(parent_center & parent_leaves[leaf])
            need(2 * intersection - len(parent_center) - 2 == recorded, "admission gain")
        gates = []
        for leaf in leaves:
            gates.append((0, 2 * v + center, [2 * v + leaf]))
        for target in range(v):
            sources = [2 * v + helper for helper in basis if target in transformed[helper]]
            if sources:
                gates.append((0, v + target, sources))
        restore_at = len(gates)
        for leaf in reversed(leaves):
            gates.append((0, 2 * v + center, [2 * v + leaf]))
        integer = replay(gates, basis)
        field = replay(gates, basis, modulus=2)
        direct = sum(len(parent_leaves.get(helper, parent_center)) for helper in basis)
        used = sum(len(transformed[helper]) for helper in basis) + 2 * len(leaves)
        need(direct - used == sum(gains[(center, leaf)] for leaf in leaves), "component saving")
        for leaf in leaves:
            locus = parent_center - parent_leaves[leaf]
            locus_total += len(locus)
            position = basis.index(leaf)
            for target in range(v):
                field_bit = 1 if target in parent_leaves[leaf] else 0
                expect = 2 if target in locus else field_bit
                got = lookup(integer, v + target, basis)[position]
                parity = lookup(field, v + target, basis)[position]
                need(got == expect and parity == field_bit, "leaf coefficient")
            need(lookup(integer, 2 * v + center, basis)[position] == 2, "additive center keeps the leaf")
            need(lookup(field, 2 * v + center, basis)[position] == 0, "F2 center drops the leaf")
        center_at = basis.index(center)
        for target in range(v):
            bit = 1 if target in parent_center else 0
            need(lookup(integer, v + target, basis)[center_at] == bit, "center integer column")
            need(lookup(field, v + target, basis)[center_at] == bit, "center F2 column")
        need(lookup(integer, 2 * v + center, basis)[center_at] == 1, "center input survives")
        need(lookup(field, 2 * v + center, basis)[center_at] == 1, "F2 center input survives")
        for leaf in leaves:
            position = basis.index(leaf)
            need(lookup(integer, 2 * v + leaf, basis) == tuple(1 if i == position else 0 for i in range(len(basis))),
                 "leaf register unchanged")

        signed = replay(gates, basis, subtract=set(range(restore_at, len(gates))))
        for leaf in leaves:
            position = basis.index(leaf)
            need(lookup(signed, 2 * v + center, basis)[position] == 0, "subtraction restores the center")
            for target in parent_center - parent_leaves[leaf]:
                need(lookup(signed, v + target, basis)[position] == 2, "subtraction leaves the target double")
        omitted = replay(gates, basis, modulus=2, skip={len(gates) - 1})
        last_leaf = leaves[0]
        need(lookup(omitted, 2 * v + center, basis)[basis.index(last_leaf)] == 1, "one omitted restore")
        if len(leaves) == 2:
            swapped = [gates[1], gates[0], *gates[2:]]
            again = replay(swapped, basis)
            parity = replay(swapped, basis, modulus=2)
            for register in range(v, 2 * v + r):
                need(lookup(again, register, basis) == lookup(integer, register, basis), "prep order integer")
                need(lookup(parity, register, basis) == lookup(field, register, basis), "prep order F2")
        backward = replay(list(reversed(gates)), basis)
        backward_field = replay(list(reversed(gates)), basis, modulus=2)
        for register in (2 * v + center, *(2 * v + leaf for leaf in leaves), *(v + target for target in range(v))):
            need(lookup(backward, register, basis) == lookup(integer, register, basis), "reverse integer")
            need(lookup(backward_field, register, basis) == lookup(field, register, basis), "reverse F2")

    need(locus_total == 555, "locus count")

    # Positive fixture: the unstarred parent columns are 0/1 and agree over Z and F2.
    parent_center = parent(WITNESS)
    parent_leaves = {leaf: parent(leaf) for leaf in LEAVES}
    plain = []
    for target in range(v):
        sources = [2 * v + helper for helper in BASIS if target in (parent_center if helper == WITNESS else parent_leaves[helper])]
        if sources:
            plain.append((0, v + target, sources))
    plain_z = replay(plain, BASIS)
    plain_f = replay(plain, BASIS, modulus=2)
    for helper in BASIS:
        column = parent_center if helper == WITNESS else parent_leaves[helper]
        position = BASIS.index(helper)
        for target in range(v):
            bit = 1 if target in column else 0
            need(lookup(plain_z, v + target, BASIS)[position] == bit, "unstarred integer")
            need(lookup(plain_f, v + target, BASIS)[position] == bit, "unstarred F2")

    # Failure control: deleting the first preparation breaks the F2 parent boundary.
    witness_leaves = list(LEAVES)
    transformed = {WITNESS: set(parent_center)}
    for leaf in witness_leaves:
        transformed[leaf] = parent_leaves[leaf] ^ parent_center
    broken = [(0, 2 * v + WITNESS, [2 * v + witness_leaves[1]])]
    for target in range(v):
        sources = [2 * v + helper for helper in BASIS if target in transformed[helper]]
        if sources:
            broken.append((0, v + target, sources))
    for leaf in reversed(witness_leaves):
        broken.append((0, 2 * v + WITNESS, [2 * v + leaf]))
    broken_field = replay(broken, BASIS, modulus=2)
    mismatches = 0
    for leaf in witness_leaves:
        column = parent_leaves[leaf]
        position = BASIS.index(leaf)
        for target in range(v):
            mismatches += lookup(broken_field, v + target, BASIS)[position] != (1 if target in column else 0)
    need(mismatches > 0, "dropped preparation must miss the parent boundary")

    # The proposed replacement fails on this explicit input: all three registers 1.
    gates = []
    for leaf in witness_leaves:
        gates.append((0, 2 * v + WITNESS, [2 * v + leaf]))
    for target in range(v):
        sources = [2 * v + helper for helper in BASIS if target in transformed[helper]]
        if sources:
            gates.append((0, v + target, sources))
    for leaf in reversed(witness_leaves):
        gates.append((0, 2 * v + WITNESS, [2 * v + leaf]))
    dirty = [0] * (2 * v + r)
    for helper in BASIS:
        dirty[2 * v + helper] = 1

    def apply(program, values, modulus=None):
        out = values[:]
        for _frame, destination, sources in program:
            acc = sum(out[source] for source in sources)
            out[destination] = (out[destination] + acc) & 1 if modulus == 2 else out[destination] + acc
        return out

    dirty_z = apply(gates, dirty)
    dirty_f = apply(gates, dirty, 2)
    need(dirty_z[v + 53] == 5 and dirty_f[v + 53] == 1, "dirty target 53")
    need(dirty_z[2 * v + WITNESS] == 5 and dirty_f[2 * v + WITNESS] == 1, "dirty center")
    need(dirty_z[v + 53] != dirty_f[v + 53], "integer replacement fails")

    # Same three inputs through the pinned D section, not only the isolated star.
    full_z = replay(section, BASIS)
    full_f = replay(section, BASIS, modulus=2)
    need(lookup(full_z, 2 * v + WITNESS, BASIS) == (1, 2, 2), "full D center integer")
    need(lookup(full_f, 2 * v + WITNESS, BASIS) == (1, 0, 0), "full D center F2")
    need(lookup(full_z, 2 * v + 38, BASIS) == (0, 1, 0), "full D leaf 38")
    need(lookup(full_z, 2 * v + 100, BASIS) == (0, 0, 1), "full D leaf 100")
    need(lookup(full_z, v + 53, BASIS) == (2, 3, 5), "full D target 53 integer")
    need(lookup(full_f, v + 53, BASIS) == (0, 1, 1), "full D target 53 F2")
    need(lookup(full_z, v + 64, BASIS) == (2, 3, 4), "full D target 64 integer")
    need(lookup(full_f, v + 64, BASIS) == (0, 1, 0), "full D target 64 F2")
    need(lookup(full_z, v + 4, BASIS) == (2, 2, 4), "full D target 4 integer")
    need(lookup(full_f, v + 4, BASIS) == (0, 0, 0), "full D target 4 F2")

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
    need(section[0][1] == 2 * v + WITNESS, "first gate is the witness preparation")
    print(
        "PASS_STAR_LEAF_INTEGER_SPLIT components=162 locus=555 witness=58 "
        "leaves=38,100 dirty=5/1 full53=2,3,5/0,1,1 profile=5129 no_new_kappa"
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit(subprocess.call([sys.executable, "-I", "-B", __file__, *sys.argv[1:]]))
    main()
