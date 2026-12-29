#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Signed reverse of the pinned helper-star D wrap: helpers restore, targets do not match F2.

Checks raise ValueError. If this file is started under -O, it re-executes without -O
because the pinned owner checker uses assertions.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

if sys.flags.optimize:
    os.execv(sys.executable, [sys.executable, "-B", str(Path(__file__).resolve()), *sys.argv[1:]])

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CANDIDATE = ROOT / "research/r439-bsection-stars-seed01/candidate.json.gz"
PARENT = ROOT / "research/e8-bit-p111-tuned/tune/bitE8mut-p111-tuned.json.gz"
CHECKER = ROOT / "research/e8-bit-p111-tuned/code/xcheck_p.py"

PINS = {
    CANDIDATE: "b452d2c2b0b2a546d1105b1da9769aa78e5c54d6f00e97b30c77e3f54ce445ee",
    PARENT: "e3e301e62bc2b41dbf1ceac0acf3d35824ebeab1848c5a2142d4577b109da52f",
    CHECKER: "af3decc877e27c00001cf56f50c6c09566e8e101297ab34c7860aed96a06d80e",
    ROOT / "research/r439-bsection-stars-seed01/README.md":
        "3a32ecbf886d6605eb7441c63ca934c6aab0942d0e7e570c3dd0795d1cf00336",
    ROOT / "research/r439-helper-stars-seed19/PROOF.md":
        "3d7bf3b23ba446653bee458af7a479874cbf94bdfd87f84cffe5857d8f0a67e1",
}


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_word(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def pin_sources():
    for path, digest in PINS.items():
        need(path.is_file(), "missing source " + str(path))
        need(sha256(path) == digest, "source pin " + path.name)


def classify_d(word):
    v = word["v"]
    d_gates = word["D"]
    need(len(d_gates) == 1195, "D length")
    need(all(g[0] == 0 for g in d_gates), "D frame")

    def kind(g):
        dest_h = g[1] >= 2 * v
        src_h = all(s >= 2 * v for s in g[2])
        dest_t = v <= g[1] < 2 * v
        src_t = all(v <= s < 2 * v for s in g[2])
        if dest_h and src_h and len(g[2]) == 1:
            return "HH"
        if dest_t and src_t and len(g[2]) == 1:
            return "TT"
        if dest_t and src_h:
            return "TH"
        return "other"

    kinds = [kind(g) for g in d_gates]
    need(kinds[:236] == ["HH"] * 236, "helper preparation block")
    need(kinds[236:542] == ["TT"] * 306, "target E block")
    need(kinds[542:653] == ["TH"] * 111, "injection block")
    need(kinds[653:959] == ["TT"] * 306, "reverse E block")
    need(kinds[959:] == ["HH"] * 236, "helper restoration block")
    need(d_gates[959:] == list(reversed(d_gates[:236])), "helper restoration is reverse preparation")
    need(d_gates[653:959] == list(reversed(d_gates[236:542])), "reverse E is reverse of E")
    need(all(g[1] >= v and all(s >= v for s in g[2]) for g in d_gates), "D touches a source")
    return d_gates


def apply_int(vals, dest, srcs, sign):
    acc = 0
    for s in srcs:
        acc += vals[s]
    vals[dest] += sign * acc


def replay_int(d_gates, init, signs):
    vals = list(init)
    for gate, sign in zip(d_gates, signs):
        apply_int(vals, gate[1], gate[2], sign)
    return vals


def replay_f2(d_gates, init):
    vals = [x & 1 for x in init]
    for _, dest, srcs in d_gates:
        acc = 0
        for s in srcs:
            acc ^= vals[s]
        vals[dest] ^= acc
    return vals


def basis(n, i):
    vals = [0] * n
    vals[i] = 1
    return vals


def helper_roles(d_gates, v, r):
    centers = set()
    leaves = set()
    for gate in d_gates[:236]:
        centers.add(gate[1])
        leaves.add(gate[2][0])
    need(len(centers) == 162 and len(leaves) == 236, "star role counts")
    need(not (centers & leaves), "center/leaf overlap")
    unused = [h for h in range(2 * v, 2 * v + r) if h not in centers and h not in leaves]
    need(len(unused) == 41, "unused helper count")
    return centers, leaves, unused


def census(word, parent):
    v, r = word["v"], word["R"]
    n = 2 * v + r
    d_gates = classify_d(word)
    parent_d = parent["D"]
    need(len(parent_d) == 111, "PR589 D length")
    centers, leaves, unused = helper_roles(d_gates, v, r)

    signs_add = [1] * 1195
    signs_sr = [1] * 653 + [-1] * 542
    signs_target_sub_helper_add = [1] * 653 + [-1] * 306 + [1] * 236
    signs_omit_restore = [1] * 653 + [-1] * 306 + [0] * 236

    f2_mismatch = 0
    for i in range(v, n):
        if replay_f2(d_gates, basis(n, i)) != replay_f2(parent_d, basis(n, i)):
            f2_mismatch += 1
    need(f2_mismatch == 0, "F2 D differs from PR589")

    parent_int_mismatch = 0
    for i in range(v, n):
        z = replay_int(parent_d, basis(n, i), [1] * 111)
        f = replay_f2(parent_d, basis(n, i))
        if z != f:
            parent_int_mismatch += 1
    need(parent_int_mismatch == 0, "PR589 integer D differs from F2")

    helper_restore = 0
    target_match = 0
    full_match = 0
    helper_split = 0
    max_abs = 0
    add_helper_restore = 0
    add_full_match = 0
    unused_split = 0
    parity_ok = 0
    sources_clean = 0
    witness_max = None

    for i in range(v, n):
        init = basis(n, i)
        z = replay_int(d_gates, init, signs_sr)
        f = replay_f2(d_gates, init)
        z_add = replay_int(d_gates, init, signs_add)
        if all(z[s] == 0 for s in range(v)):
            sources_clean += 1
        if all(z[h] == (1 if h == i else 0) for h in range(2 * v, n)):
            helper_restore += 1
        if all(z[t] == f[t] for t in range(v, 2 * v)):
            target_match += 1
        if z == f:
            full_match += 1
        if i >= 2 * v and any(z[t] not in (0, 1) for t in range(v, 2 * v)):
            helper_split += 1
        if i in unused and z != f:
            unused_split += 1
        max_abs = max(max_abs, max(abs(x) for x in z))
        if [x & 1 for x in z] == f:
            parity_ok += 1
        if all(z_add[h] == (1 if h == i else 0) for h in range(2 * v, n)):
            add_helper_restore += 1
        if z_add == f:
            add_full_match += 1
        if i == 349:
            witness_max = (max(abs(z[t]) for t in range(v, 2 * v)), z[191], f[191])

    need(sources_clean == 550, "signed reverse moved a source")
    need(helper_restore == 550, "signed reverse failed to restore a helper")
    need(target_match == 111 and full_match == 111, "signed reverse target/full match counts")
    need(helper_split == 439, "helper-column split count")
    need(unused_split == 41, "unused-helper split count")
    need(max_abs == 10, "signed reverse max abs")
    need(parity_ok == 550, "signed reverse parity")
    need(add_helper_restore == 314, "shipped ADD helper restoration count")
    need(add_full_match == 12, "shipped ADD full-match count")
    need(witness_max == (10, -10, 0), "helper 349 witness")

    # Dirty witnesses.
    dirty = [0] * n
    dirty[260] = 1
    dirty[280] = 1
    z = replay_int(d_gates, dirty, signs_sr)
    f = replay_f2(d_gates, dirty)
    need(z[260] == 1 and z[280] == 1 and f[260] == 1 and f[280] == 1, "dirty helpers restored")
    need(z[111] == 2 and f[111] == 0, "dirty target 0")
    need(sum(1 for j in range(n) if z[j] != f[j]) == 70, "dirty split count")

    unused_init = basis(n, 233)
    z = replay_int(d_gates, unused_init, signs_sr)
    f = replay_f2(d_gates, unused_init)
    need(z[233] == 1 and f[233] == 1, "unused helper 233 restored")
    need(z[111] == -1 and f[111] == 1, "unused helper 233 target 0")
    need(sum(1 for t in range(v, 2 * v) if z[t] != f[t]) == 51, "unused helper 233 target diffs")

    # Target basis agrees.
    t0 = basis(n, 111)
    need(replay_int(d_gates, t0, signs_sr) == replay_f2(d_gates, t0), "target basis column")

    # Zero stays zero.
    need(replay_int(d_gates, [0] * n, signs_sr) == [0] * n, "zero input")

    return dict(
        helper_restore=helper_restore,
        helper_split=helper_split,
        unused_split=unused_split,
        max_abs=max_abs,
        add_helper_restore=add_helper_restore,
        dirty_target=2,
        unused_target=-1,
        centers=len(centers),
        leaves=len(leaves),
        unused=len(unused),
        signs_target_sub_helper_add=signs_target_sub_helper_add,
        signs_omit_restore=signs_omit_restore,
        d_gates=d_gates,
        n=n,
        v=v,
    )


def controls(info):
    d_gates = info["d_gates"]
    n, v = info["n"], info["v"]
    signs_sr = [1] * 653 + [-1] * 542

    def reject(label, fn):
        try:
            fn()
        except ValueError:
            return label
        raise ValueError("negative control accepted: " + label)

    rejected = []

    # Shipped ADD does not restore center 280 after leaf 260 = 1.
    init = basis(n, 260)
    z_add = replay_int(d_gates, init, [1] * 1195)
    rejected.append(reject(
        "shipped ADD restores helpers",
        lambda: need(z_add[280] == 0, "shipped ADD restored center"),
    ))
    need(z_add[260] == 1 and z_add[280] == 2, "shipped ADD center double")

    # Reverse target subtraction with helper restoration still ADD leaves the center dirty.
    z_mix = replay_int(d_gates, init, info["signs_target_sub_helper_add"])
    rejected.append(reject(
        "target-only signed reverse restores helpers",
        lambda: need(z_mix[280] == 0, "target-only reverse restored center"),
    ))
    need(z_mix[280] == 2, "target-only reverse center")

    # Omitting helper restoration leaves the prepared center.
    z_omit = replay_int(d_gates, init, info["signs_omit_restore"])
    rejected.append(reject(
        "omitted helper restoration",
        lambda: need(z_omit[280] == 0, "omitted restoration restored center"),
    ))
    need(z_omit[280] == 1, "omitted restoration center value")

    # Signed reverse of helper 349 is not the F2 map.
    z = replay_int(d_gates, basis(n, 349), signs_sr)
    f = replay_f2(d_gates, basis(n, 349))
    rejected.append(reject(
        "signed reverse equals F2 on helper 349",
        lambda: need(z == f, "helper 349 matched F2"),
    ))

    # Mutated pin must fail.
    rejected.append(reject(
        "mutated candidate pin",
        lambda: need(sha256(CANDIDATE) == "0" * 64, "source pin candidate.json.gz"),
    ))

    # Dropping the last restoration gate breaks helper restoration on the first edge.
    short = d_gates[:-1]
    z_short = replay_int(short, init, [1] * 653 + [-1] * 541)
    rejected.append(reject(
        "dropped last restoration",
        lambda: need(z_short[280] == 0, "dropped restoration restored center"),
    ))

    need(len(rejected) == 6, "control count")
    return rejected


def check_owner(word):
    import importlib.util
    spec = importlib.util.spec_from_file_location("star_d_owner", CHECKER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _dim, _labels, flow, hyp, conclusions, _ = mod.check(word)
    need(hyp["H2_D_frame0_targets_from_helpers"] is False, "H2 unexpectedly true")
    need(conclusions["K_equals_D"] is False, "K_equals_D unexpectedly true")
    need(hyp["H1_no_target_feeds_z"] and hyp["H3_A_z_only_scatter_targets_B_split"], "H1/H3")
    need(hyp["H4_C_literal_reverse_at_full"] and hyp["H5_V_identity"], "H4/H5")
    # Paid profile is a property of frame paths, not of this integer reinterpretation.
    # Recompute from the owner flow totals plus nested climbs already checked by the parent package.
    ranks = Counter(t["rank"] for t in flow["totals"])
    need(sum(ranks.values()) == 9, "copied totals")
    return hyp, conclusions


def main():
    pin_sources()
    word = load_word(CANDIDATE)
    parent = load_word(PARENT)
    info = census(word, parent)
    rejected = controls(info)
    check_owner(word)
    print(
        "PASS_STAR_D_SIGNED_REVERSE "
        f"helpers={info['helper_restore']}/550 split={info['helper_split']} "
        f"unused={info['unused_split']} maxabs={info['max_abs']} "
        f"add_restore={info['add_helper_restore']} dirty=2/0 unused233=-1/1 "
        f"controls={len(rejected)} no_new_kappa"
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("FAIL_STAR_D_SIGNED_REVERSE", exc, file=sys.stderr)
        sys.exit(1)
