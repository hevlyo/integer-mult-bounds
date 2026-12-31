#!/usr/bin/env python3
"""Absolute phase of selected #7000 chart maps scales as i^{p f}.

The all-width statement is Lemma B in PROOF.md. This program binds it to the
selected shared-wire word and checks the phase gates on that word's operators.
"""

from collections import Counter
from hashlib import sha256
import gzip
import importlib.util
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
WORD = ROOT / "research/shared-wire-split-composition/data/final.json.gz"
CLIFFORD = ROOT / "research/shared-wire-split-composition/frozen/clifford_exact.py"
NATIVE = ROOT / "research/shared-wire-split-composition/frozen/native_verify.py"
WORD_SHA256 = "2b94953dc14a122e3ef089633f05b58ec689ec5156feb7c784ed3e137dc01883"
CLIFFORD_SHA256 = "2982ead07721e83358dc67c6f49c2b4c16a236a6bebdfd72f58221be1f5d0962"
NATIVE_SHA256 = "3049471905b47b385c88378a1a3be7a18b8858aadd035b8a6da2f4a03b470f38"
MOVE_PAIR_PHASE = {0: 1094, 1: 1015, 2: 266, 3: 596}
MOVE_EVENT_PHASE = {0: 2426, 1: 2319, 2: 466, 3: 1099}
HELPER_ONLY_PHASE = {0: 18, 1: 36, 2: 14, 3: 18}
CATALOGUE_PHASE = {0: 1112, 1: 1051, 2: 280, 3: 614}
MAIN_LEFT_PHASE = {0: 104}
MAIN_RIGHT_PHASE = {3: 104}


def need(ok, why):
    if not ok:
        raise ValueError(why)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def span(basis):
    out = {0}
    for value in basis:
        need(type(value) is int and 0 < value < 512 and value not in out, "Independent frame vector")
        out |= {point ^ value for point in tuple(out)}
    return frozenset(out)


def walk(word):
    """Chart transport of the selected #7000 word. Returns MOVE endpoint pairs."""
    public = word["public"]
    owned = word["owned_fields"]
    need(word.get("schema") == "p104-accumulated-block-composition/2", "Selected word schema")
    need(public == 1480 and owned == 51, "Selected inventory")
    need(len(word["initial"]) == len(word["final"]) == public, "Public boundary")
    frames = [span(row) for row in word["frames"]]
    current = list(word["initial"]) + [None] * owned
    live = set()
    moves = []
    counts = Counter()
    owned_up = 0
    for event in word["program"]:
        need(isinstance(event, list) and event, "Event shape")
        op, role = event[0], event[1]
        need(op in ("MOVE", "INIT", "CLEAR", "ADD", "SCALE", "COPY"), "Opcode")
        need(isinstance(role, int) and 0 <= role < public + owned, "Role")
        counts[op] += 1
        if op == "MOVE":
            need(len(event) == 5 and type(event[4]) is bool, "MOVE shape")
            source, destination, private = event[2], event[3], event[4]
            need(current[role] == source, "MOVE leaves the recorded chart")
            need((role >= public) is private, "MOVE ownership flag")
            need(0 <= source < len(frames) and 0 <= destination < len(frames), "Frame index")
            if private:
                need(frames[destination] < frames[source] or frames[source] < frames[destination],
                     "Owned transport stays nested")
                if frames[source] < frames[destination]:
                    owned_up += 1
            else:
                need(frames[source] < frames[destination], "Public transport enlarges the chart")
            current[role] = destination
            moves.append((source, destination, abs(len(word["frames"][destination]) - len(word["frames"][source]))))
        elif op == "INIT":
            need(len(event) == 3 and role >= public and role not in live, "INIT")
            live.add(role)
            current[role] = event[2]
        elif op == "CLEAR":
            need(len(event) == 3 and role in live and current[role] == event[2], "CLEAR")
            live.remove(role)
            current[role] = None
        else:
            frame = event[-1]
            need(current[role] == frame, "Scalar destination chart")
            if op != "SCALE":
                source = event[2]
                need(isinstance(source, int) and source != role, "Scalar source")
                need(current[source] == frame, "Common scalar chart")
    need(not live and current[:public] == word["final"], "Public exit charts")
    need(counts["MOVE"] == 6310 and counts["ADD"] == 61180, "Selected opcode counts")
    need(counts["SCALE"] == 3662 and counts["COPY"] == 1, "Selected scalar counts")
    need(counts["INIT"] == 54 and counts["CLEAR"] == 54, "Selected owned lifetimes")
    need(owned_up == 23, "Owned rises")
    return moves


def reject(word, mutate):
    trial = json.loads(json.dumps(word))
    mutate(trial)
    try:
        walk(trial)
    except ValueError:
        return
    raise ValueError("Mutated word was accepted")


def rotate_state(native, state, power):
    value, denominator = state
    return {addr: native.rotate(pair, power) for addr, pair in value.items()}, denominator


def recipe_phase(clifford, native, operator):
    record, _compiled = clifford.lower_child(operator)
    recipe = native.recipe(record)
    gates = [gate[1] for gate in recipe if gate[0] == "phase"]
    phase = sum(gates) % 4
    if record["rank"] == 0:
        need(record["right"] is None and record["left"]["phase"] == phase, "Rank-zero phase location")
    else:
        need(record["right"] is not None, "Positive-rank right factor")
        need(record["left"]["phase"] == 0 and record["right"]["phase"] == phase, "Phase location")
    return record, recipe, phase


def check_sample(native, recipe, phase):
    stripped = tuple(gate for gate in recipe if gate[0] != "phase")
    full = native.state(recipe)
    free = native.state(stripped)
    need(rotate_state(native, free, phase) == full, "Global phase gate")
    need(rotate_state(native, free, (phase + 1) % 4) != full, "Off-by-one phase")
    need(((2 * phase) % 4 == phase) is (phase == 0), "Width-2 phase witness")


def main():
    need(not sys.flags.optimize, "Verifier assertions must stay enabled")
    raw = WORD.read_bytes()
    need(sha256(raw).hexdigest() == WORD_SHA256, "Selected word bytes")
    need(sha256(CLIFFORD.read_bytes()).hexdigest() == CLIFFORD_SHA256, "Clifford compiler bytes")
    need(sha256(NATIVE.read_bytes()).hexdigest() == NATIVE_SHA256, "Native interpreter bytes")
    word = json.loads(gzip.decompress(raw))
    moves = walk(word)
    first_move = next(i for i, event in enumerate(word["program"]) if event[0] == "MOVE")

    def bad_source(trial):
        trial["program"][first_move][2] = (trial["program"][first_move][2] + 1) % len(trial["frames"])

    def bad_nesting(trial):
        trial["program"][first_move][3] = trial["program"][first_move][2]

    reject(word, bad_source)
    reject(word, bad_nesting)

    clifford = load(CLIFFORD, "selected_phase_clifford")
    native = load(NATIVE, "selected_phase_native")
    used = {frame for source, destination, _rank in moves for frame in (source, destination)}
    main_fields = set(word["live"]) | {x + 112 for x in word["live"]}
    main_fields |= set(word["hosted"]["X2"]) | set(word["hosted"]["Y2"])
    helpers = []
    for role in range(word["public"]):
        if role not in main_fields:
            helpers.append((word["initial"][role], word["final"][role]))
            used.add(word["initial"][role])
            used.add(word["final"][role])
    need(len(main_fields) == 400 and len(helpers) == 1080, "Public inventory")
    charts = {i: clifford.canonical_frame(9, tuple(word["frames"][i])) for i in used}

    pair_phase = {}
    samples = {}
    for source, destination, rank in moves:
        key = (source, destination)
        if key in pair_phase:
            need(pair_phase[key][0] == rank, "Repeated MOVE rank")
            continue
        record, recipe, phase = recipe_phase(
            clifford, native, charts[source].adjoint().then(charts[destination])
        )
        need(record["rank"] == rank, "MOVE rank")
        pair_phase[key] = (rank, phase, recipe)
        samples.setdefault(phase, recipe)
    need(len(pair_phase) == 2971, "Distinct MOVE operators")
    pairs = Counter(phase for _rank, phase, _recipe in pair_phase.values())
    events = Counter(pair_phase[(source, destination)][1] for source, destination, _rank in moves)
    need(dict(pairs) == MOVE_PAIR_PHASE and dict(events) == MOVE_EVENT_PHASE, "MOVE phase census")

    helper_pairs = {}
    for source, destination in helpers:
        key = (source, destination)
        if key in helper_pairs:
            continue
        record, recipe, phase = recipe_phase(
            clifford, native, charts[source].adjoint().then(charts[destination])
        )
        rank = abs(len(word["frames"][destination]) - len(word["frames"][source]))
        need(record["rank"] == rank > 0, "Helper rank")
        helper_pairs[key] = (rank, phase, recipe)
        samples.setdefault(("helper", phase), recipe)
    need(len(helper_pairs) == 182, "Distinct helper operators")
    helper_only = {key: value for key, value in helper_pairs.items() if key not in pair_phase}
    need(len(helper_only) == 86, "Helper-only operators")
    helper_only_phase = Counter(phase for _rank, phase, _recipe in helper_only.values())
    need(dict(helper_only_phase) == HELPER_ONLY_PHASE, "Helper-only phase census")
    catalogue = dict(pair_phase)
    catalogue.update(helper_only)
    need(len(catalogue) == 3057, "Complete paid/helper catalogue")
    catalogue_phase = Counter(phase for _rank, phase, _recipe in catalogue.values())
    need(dict(catalogue_phase) == CATALOGUE_PHASE, "Catalogue phase census")

    left_phase = Counter()
    right_phase = Counter()
    adapter_samples = {}
    for port, q in zip(word["live"], word["ports"]):
        start = word["initial"][port]
        finish = word["final"][port + 112]
        if start not in charts:
            charts[start] = clifford.canonical_frame(9, tuple(word["frames"][start]))
        if finish not in charts:
            charts[finish] = clifford.canonical_frame(9, tuple(word["frames"][finish]))
        left_record, left_recipe, left = recipe_phase(
            clifford, native, clifford.cgate(9, q, 1).adjoint().then(charts[start])
        )
        right_record, right_recipe, right = recipe_phase(
            clifford,
            native,
            charts[finish].adjoint().then(clifford.cgate(9, q, -1).then(clifford.fourier(9))),
        )
        need(left_record["rank"] == 0 and right_record["rank"] == 0, "Main adapters are monomial")
        left_phase[left] += 1
        right_phase[right] += 1
        adapter_samples.setdefault(("left", left), left_recipe)
        adapter_samples.setdefault(("right", right), right_recipe)
    need(dict(left_phase) == MAIN_LEFT_PHASE, "Main input adapter phases")
    need(dict(right_phase) == MAIN_RIGHT_PHASE, "Main output adapter phases")

    for phase, recipe in samples.items():
        residue = phase[1] if isinstance(phase, tuple) else phase
        check_sample(native, recipe, residue)
    for (_kind, residue), recipe in adapter_samples.items():
        check_sample(native, recipe, residue)

    print(
        "PASS_SELECTED_MOVE_PHASE_POWER"
        f" move_pairs={len(pair_phase)} move_events={len(moves)}"
        f" move_phase0_pairs={MOVE_PAIR_PHASE[0]} move_phase0_events={MOVE_EVENT_PHASE[0]}"
        f" move_nontrivial_pairs={sum(MOVE_PAIR_PHASE[p] for p in (1, 2, 3))}"
        f" move_nontrivial_events={sum(MOVE_EVENT_PHASE[p] for p in (1, 2, 3))}"
        f" helper_only={len(helper_only)} catalogue={len(catalogue)}"
        f" catalogue_nontrivial={sum(CATALOGUE_PHASE[p] for p in (1, 2, 3))}"
        f" main_right_phase3={MAIN_RIGHT_PHASE[3]}"
    )


if __name__ == "__main__":
    main()
