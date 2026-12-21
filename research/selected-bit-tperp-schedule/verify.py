#!/usr/bin/env python3
"""Independent frame census of the selected 111-port bit word.

Checks that every target reaches its live t-perp during B, that C does not
touch targets, and that the pinned checker would still accept a nested
closing climb. Does not import the pinned checker. Apache-2.0.
"""
from __future__ import annotations

import copy
import gzip
import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = Path(__file__).resolve().parent
TUNED = ROOT / "research/e8-bit-p111-tuned/tune/bitE8mut-p111-tuned.json.gz"
BASE = ROOT / "research/e8-bit-p111-tuned/data/bitE8mut-p111.json.gz"
CHECKER = ROOT / "research/e8-bit-p111-tuned/code/xcheck_p.py"
LEMMA = ROOT / "research/e8-bit-r420/README.md"
SELECTED = ROOT / "certificates/selected-result.json"

PINS = {
    TUNED: "e3e301e62bc2b41dbf1ceac0acf3d35824ebeab1848c5a2142d4577b109da52f",
    BASE: "1bc3c53d4baf4927c6a00c339ea3975516471a48074d4d97c6addaded2a4d858",
    CHECKER: "af3decc877e27c00001cf56f50c6c09566e8e101297ab34c7860aed96a06d80e",
    LEMMA: "9807be57c6adf26b30e4f54e2f8160075bbc05091f1a6d157e43d2a4620c1c9f",
    SELECTED: "10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32",
}

LEMMA_SENTENCE = "Targets reach t⊥ in B and C does not touch them."
CLOSING_CLIMB = 'need(self.nested(cur[r], f) and self.fdim[cur[r]] < self.fdim[f], "final climb of %d not nested" % r)'


class Reject(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise Reject(msg)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_word(path: Path):
    return json.loads(gzip.open(path, "rt").read())


def rref(rows):
    if not rows:
        return [], []
    m = [[Fraction(x) for x in r] for r in rows]
    pivots = []
    rk = 0
    ncol = len(m[0])
    for col in range(ncol):
        pivot = next((i for i in range(rk, len(m)) if m[i][col] != 0), None)
        if pivot is None:
            continue
        m[rk], m[pivot] = m[pivot], m[rk]
        inv = 1 / m[rk][col]
        m[rk] = [a * inv for a in m[rk]]
        for i in range(len(m)):
            if i != rk and m[i][col] != 0:
                factor = m[i][col]
                m[i] = [a - factor * b for a, b in zip(m[i], m[rk])]
        pivots.append(col)
        rk += 1
    return m[:rk], pivots


def rank(rows):
    basis, _ = rref(rows)
    return len(basis)


def nullspace(rows, ncol=8):
    if not rows:
        return [[int(i == j) for j in range(ncol)] for i in range(ncol)]
    basis, pivots = rref(rows)
    free = [c for c in range(ncol) if c not in pivots]
    out = []
    for free_col in free:
        vec = [Fraction(0)] * ncol
        vec[free_col] = Fraction(1)
        for row, pivot in zip(basis, pivots):
            vec[pivot] = -row[free_col]
        den = 1
        for value in vec:
            den = den * value.denominator // math_gcd(den, value.denominator)
        out.append([int(value * den) for value in vec])
    return out


def math_gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


class Frames:
    def __init__(self, word):
        self.w = word
        self.v = word["v"]
        self.R = word["R"]
        self.n = 2 * self.v + self.R
        need(word["h"] == 8 and word["v"] == 111 and word["R"] == 439, "unexpected word header")
        self.lines = [tuple(int(a) for a in row) for row in word["lines"]]
        need(len(self.lines) == self.v, "label count")
        self.frames = word["frames"]
        self.fdim = [rank([self.lines[i] for i in frame]) for frame in self.frames]
        self.fperp = [nullspace([self.lines[i] for i in frame]) for frame in self.frames]
        full = [k for k, dim in enumerate(self.fdim) if dim == 8]
        zero = [k for k, dim in enumerate(self.fdim) if dim == 0]
        need(len(full) == 1 and len(zero) == 1, "need unique full and zero frames")
        self.full, self.zero = full[0], zero[0]
        self._nest = {}
        self.tperp = [self._tperp_frame(t) for t in range(self.v)]

    def ip(self, a, b):
        total = sum(x * y for x, y in zip(a, b))
        need(total % 2 == 0, "form not integral")
        return total // 2

    def nested(self, a, b):
        key = (a, b)
        cached = self._nest.get(key)
        if cached is not None:
            return cached
        if a == b:
            self._nest[key] = True
            return True
        if self.fdim[a] > self.fdim[b]:
            self._nest[key] = False
            return False
        ok = all(
            all(sum(x * y for x, y in zip(self.lines[i], normal)) == 0 for normal in self.fperp[b])
            for i in self.frames[a]
        )
        self._nest[key] = ok
        return ok

    def _tperp_frame(self, t):
        perp = sorted(i for i in range(self.v) if self.ip(self.lines[i], self.lines[t]) == 0)
        matches = [k for k, frame in enumerate(self.frames) if sorted(frame) == perp]
        need(len(matches) == 1, "target %d live t-perp is not a unique catalogue frame" % t)
        need(self.fdim[matches[0]] == 7, "target %d t-perp is not rank 7" % t)
        return matches[0]

    def climb(self, cur, register, frame):
        if cur[register] == frame:
            return
        need(
            self.nested(cur[register], frame) and self.fdim[cur[register]] < self.fdim[frame],
            "climb not nested: register %d from frame %d to frame %d" % (register, cur[register], frame),
        )
        cur[register] = frame

    def replay_frames(self, sections):
        word = self.w
        cur = list(word["start"])
        writes = {t: [] for t in range(self.v)}
        for section in sections:
            if section == "scatter":
                need(all(self.fdim[cur[self.v + t]] == 0 for t in range(self.v)), "target left frame 0 before scatter")
                continue
            for index, gate in enumerate(word[section]):
                frame, dest, srcs = gate
                for register in [dest] + list(srcs):
                    self.climb(cur, register, frame)
                if section == "B" and self.v <= dest < 2 * self.v:
                    writes[dest - self.v].append(index)
        return cur, writes

    def closing_climb_accepts(self, current, final):
        if current == final:
            return True
        return self.nested(current, final) and self.fdim[current] < self.fdim[final]

    def f2_map_ok(self):
        word, v, n = self.w, self.v, self.n
        val = [1 << r for r in range(n)]

        def run(section):
            for frame, dest, srcs in word[section]:
                acc = 0
                for src in srcs:
                    acc ^= val[src]
                val[dest] ^= acc

        run("D")
        run("A")
        copies = [val[q] for q in word["ret"]]
        for t, row in enumerate(word["scatter"]):
            for k in row:
                val[v + t] ^= copies[k]
        run("B")
        run("C")
        bad_s = [s for s in range(v) if val[s] != 1 << s]
        bad_h = [r for r in range(2 * v, n) if val[r] != 1 << r]
        bad_t = [t for t in range(v) if val[v + t] != (1 << (v + t)) | (1 << t)]
        return not (bad_s or bad_h or bad_t), bad_t


def itinerary_counts(frames: Frames, writes):
    counts = Counter()
    for t in range(frames.v):
        dims = tuple(frames.fdim[frames.w["B"][k][0]] for k in writes[t])
        counts[dims] += 1
    return {"-".join(str(x) for x in key): counts[key] for key in sorted(counts)}


def last_write_legality(frames: Frames, writes):
    word = frames.w
    unique_nested = 0
    second_is_full = 0
    for t in range(frames.v):
        last = writes[t][-1]
        cur = list(word["start"])
        for section in ("D", "A"):
            for gate in word[section]:
                frame, dest, srcs = gate
                for register in [dest] + list(srcs):
                    frames.climb(cur, register, frame)
        for index, gate in enumerate(word["B"]):
            if index == last:
                break
            frame, dest, srcs = gate
            for register in [dest] + list(srcs):
                frames.climb(cur, register, frame)
        dest = word["B"][last][1]
        srcs = word["B"][last][2]
        operands = [dest] + list(srcs)
        legal = []
        for frame in range(len(frames.frames)):
            ok = True
            for register in operands:
                if cur[register] == frame:
                    continue
                if not (frames.nested(cur[register], frame) and frames.fdim[cur[register]] < frames.fdim[frame]):
                    ok = False
                    break
            if ok:
                legal.append(frame)
        nested_or_equal = [
            frame
            for frame in legal
            if frame == frames.tperp[t]
            or (frames.nested(frame, frames.tperp[t]) and frames.fdim[frame] < frames.fdim[frames.tperp[t]])
        ]
        if nested_or_equal == [frames.tperp[t]]:
            unique_nested += 1
        others = [frame for frame in legal if frame != frames.tperp[t]]
        if others == [frames.full]:
            second_is_full += 1
        need(word["B"][last][0] == frames.tperp[t], "last B write of target %d is not t-perp" % t)
        need(len(srcs) == 3 and all(not (frames.v <= s < 2 * frames.v) for s in srcs), "last B write sources")
    return unique_nested, second_is_full


def census(path: Path):
    word = load_word(path)
    frames = Frames(word)
    lemma = LEMMA.read_text()
    need(LEMMA_SENTENCE in lemma, "pinned lemma sentence missing")
    checker = CHECKER.read_text()
    need(CLOSING_CLIMB in checker, "pinned checker closing-climb test missing")
    need('target %d final frame is not t-perp (live labels)' in checker, "pinned checker t-perp final test missing")

    after_b, writes = frames.replay_frames(("D", "A", "scatter", "B"))
    after_c, _ = frames.replay_frames(("D", "A", "scatter", "B", "C"))
    need(all(len(writes[t]) >= 1 for t in range(frames.v)), "a target is never written in B")
    arrivals = []
    parked = []
    for t in range(frames.v):
        need(after_b[frames.v + t] == frames.tperp[t], "target %d is not on t-perp after B" % t)
        need(after_c[frames.v + t] == frames.tperp[t], "target %d left t-perp after C" % t)
        need(word["final"][frames.v + t] == frames.tperp[t], "declared final frame of target %d is not t-perp" % t)
        arrivals.append(writes[t][-1])
        if after_b[frames.v + t] != word["final"][frames.v + t]:
            parked.append(t)
    need(not parked, "a target still needs a closing climb")
    need(all(after_c[r] == word["final"][r] for r in range(frames.n)), "after C a register is off its declared final frame")
    need(all(not (frames.v <= gate[1] < 2 * frames.v) and all(not (frames.v <= s < 2 * frames.v) for s in gate[2]) for gate in word["C"]),
         "C touches a target")
    f2_ok, _ = frames.f2_map_ok()
    need(f2_ok, "F2 identity failed on the pinned word")
    unique_nested, second_is_full = last_write_legality(frames, writes)
    need(unique_nested == frames.v, "last-write nested frame is not unique")
    need(second_is_full == frames.v, "last-write second legal frame is not the full frame")

    source_dims = Counter(frames.fdim[after_b[s]] for s in range(frames.v))
    helper_dims = Counter(frames.fdim[after_b[r]] for r in range(2 * frames.v, frames.n))
    return {
        "path": str(path.relative_to(ROOT)),
        "v": frames.v,
        "registers": frames.n,
        "frames": len(frames.frames),
        "gates": {name: len(word[name]) for name in ("D", "A", "B", "C")},
        "b_target_writes": sum(len(writes[t]) for t in range(frames.v)),
        "targets_on_tperp_after_b": frames.v,
        "targets_written_in_b": frames.v,
        "itineraries": itinerary_counts(frames, writes),
        "first_tperp_arrival_b_index_min": min(arrivals),
        "first_tperp_arrival_b_index_max": max(arrivals),
        "arrival_equals_last_b_write": True,
        "c_touches_targets": 0,
        "after_c_matches_declared_final": True,
        "closing_climbs_needed_after_c": 0,
        "after_b_source_dims": {str(k): source_dims[k] for k in sorted(source_dims)},
        "after_b_helper_dims": {str(k): helper_dims[k] for k in sorted(helper_dims)},
        "after_b_sources_already_full": sum(1 for s in range(frames.v) if frames.fdim[after_b[s]] == 8),
        "after_b_helpers_already_full": sum(1 for r in range(2 * frames.v, frames.n) if frames.fdim[after_b[r]] == 8),
        "last_write_unique_nested_tperp": unique_nested,
        "last_write_second_legal_frame_is_full": second_is_full,
        "f2_identity": True,
        "tperp_live_sizes": {str(k): v for k, v in sorted(Counter(len(frames.frames[frames.tperp[t]]) for t in range(frames.v)).items())},
    }, frames, word, writes


def mutate_and_expect(word, frames: Frames, mutator, predicate, label):
    mutated = copy.deepcopy(word)
    mutator(mutated)
    frames_m = Frames(mutated)
    try:
        cur_b, _ = frames_m.replay_frames(("D", "A", "scatter", "B"))
        cur_c, _ = frames_m.replay_frames(("D", "A", "scatter", "B", "C"))
        f2_ok, bad_t = frames_m.f2_map_ok()
        climb_ok = all(frames_m.closing_climb_accepts(cur_c[r], mutated["final"][r]) for r in range(frames_m.n))
        finals_are_tperp = all(
            sorted(mutated["frames"][mutated["final"][frames_m.v + t]])
            == sorted(i for i in range(frames_m.v) if frames_m.ip(frames_m.lines[i], frames_m.lines[t]) == 0)
            for t in range(frames_m.v)
        )
        observed = {
            "f2_ok": f2_ok,
            "bad_targets": bad_t,
            "closing_climb_ok": climb_ok,
            "finals_are_tperp": finals_are_tperp,
            "target0_after_b": cur_b[frames_m.v],
            "target0_after_b_dim": frames_m.fdim[cur_b[frames_m.v]],
            "target0_nested_in_tperp": frames_m.nested(cur_b[frames_m.v], frames.tperp[0]),
            "rejected": False,
            "reason": None,
        }
    except Reject as exc:
        observed = {
            "f2_ok": None,
            "bad_targets": None,
            "closing_climb_ok": None,
            "finals_are_tperp": None,
            "target0_after_b": None,
            "target0_after_b_dim": None,
            "target0_nested_in_tperp": None,
            "rejected": True,
            "reason": str(exc),
        }
    need(predicate(observed), "control %s failed: %s" % (label, observed))
    return observed


def controls(word, frames: Frames, writes):
    last = writes[0][-1]
    first = writes[0][0]
    rank6 = next(k for k in range(len(frames.frames)) if frames.fdim[k] == 6 and frames.nested(k, frames.tperp[0]))

    omitted = mutate_and_expect(
        word,
        frames,
        lambda w: w["B"].pop(last),
        lambda o: (not o["rejected"]) and (not o["f2_ok"]) and o["bad_targets"] == [0]
        and o["closing_climb_ok"] and o["target0_nested_in_tperp"] and o["target0_after_b_dim"] < 7,
        "omit-last-B-write",
    )
    full_retarget = mutate_and_expect(
        word,
        frames,
        lambda w: w["B"][last].__setitem__(0, frames.full),
        lambda o: (not o["rejected"]) and o["f2_ok"] and (not o["closing_climb_ok"]) and o["target0_after_b"] == frames.full,
        "retarget-last-write-to-full",
    )
    rank6_retarget = mutate_and_expect(
        word,
        frames,
        lambda w: w["B"][last].__setitem__(0, rank6),
        lambda o: o["rejected"] and o["reason"].startswith("climb not nested"),
        "retarget-last-write-to-rank6",
    )
    wrong_final = mutate_and_expect(
        word,
        frames,
        lambda w: w["final"].__setitem__(frames.v, frames.zero),
        lambda o: (not o["rejected"]) and o["f2_ok"] and (not o["finals_are_tperp"])
        and (not frames.closing_climb_accepts(frames.tperp[0], frames.zero)),
        "wrong-final-frame",
    )
    parked_predicate = frames.closing_climb_accepts(word["start"][frames.v], frames.tperp[0])
    need(frames.w["start"][frames.v] == frames.zero, "target 0 does not start at frame 0")
    need(parked_predicate, "closing-climb predicate rejects a nested start frame")
    need(first != last, "target 0 does not have two B writes")
    return {
        "omit_last_b_write_target0": {
            "f2_ok": omitted["f2_ok"],
            "bad_targets": omitted["bad_targets"],
            "closing_climb_ok": omitted["closing_climb_ok"],
            "parked_dim": omitted["target0_after_b_dim"],
        },
        "retarget_last_write_to_full": {
            "f2_ok": full_retarget["f2_ok"],
            "closing_climb_ok": full_retarget["closing_climb_ok"],
        },
        "retarget_last_write_to_rank6": {
            "rejected": rank6_retarget["rejected"],
            "reason_prefix": "climb not nested",
        },
        "wrong_final_frame": {
            "finals_are_tperp": wrong_final["finals_are_tperp"],
            "closing_climb_from_tperp_to_zero": False,
        },
        "closing_climb_predicate_accepts_frame0_to_tperp": True,
        "rank6_nested_in_target0_tperp": rank6,
    }


def main():
    for path, digest in PINS.items():
        need(path.is_file(), "missing pin %s" % path)
        need(sha256(path) == digest, "pin mismatch %s" % path)
    selected = json.loads(SELECTED.read_text())
    need(selected["decimal"] == "0.001672660197076918", "selected decimal changed")

    tuned, frames, word, writes = census(TUNED)
    base, _, _, _ = census(BASE)
    need(tuned["itineraries"] == base["itineraries"], "PR555 and PR589 target itineraries differ")
    observed_controls = controls(word, frames, writes)

    receipt = {
        "status": "PASS_SELECTED_BIT_TPERP_SCHEDULE",
        "selected_kappa": selected["decimal"],
        "lemma_sentence": LEMMA_SENTENCE,
        "tuned": tuned,
        "base_pr555": {
            "targets_on_tperp_after_b": base["targets_on_tperp_after_b"],
            "itineraries": base["itineraries"],
            "after_c_matches_declared_final": base["after_c_matches_declared_final"],
        },
        "controls": observed_controls,
        "scope": (
            "Finite frame census of the pinned PR589 and PR555 111-port words. "
            "H1-H5 do not force the B schedule. No new kappa. Cold replay not run."
        ),
    }
    receipt = json.loads(json.dumps(receipt, sort_keys=True))
    expected_path = PACKAGE / "EXPECTED.json"
    if expected_path.is_file():
        expected = json.loads(expected_path.read_text())
        need(receipt == expected, "receipt differs from EXPECTED.json")
    json.dump(receipt, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    print(receipt["status"])


if __name__ == "__main__":
    try:
        main()
    except Reject as exc:
        print("REJECT", exc)
        sys.exit(1)
