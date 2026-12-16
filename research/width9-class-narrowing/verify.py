#!/usr/bin/env python3
"""Optimistic moments for uniform narrowings of the selected width-9 helpers.

The selected T16 gauge44 word has 240 helpers of width 9. This check prices
every uniform drop of that class under the fixed-capacity charge used for the
width-6 screen: paid-rank excess stays 1856, freed width returns as idle, and
idle is packed at rank at most 48. It is an upper bound for that charge, not a
circuit, an owner map, or a new kappa.
"""

import hashlib
import importlib.util
import json
from collections import Counter
from decimal import Decimal, ROUND_FLOOR, localcontext
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SPEC = "research/complex-t16-rare-pattern-exchanges/data/SPEC.json"
PLAN = "research/gauge44-slots/data/PLAN.json"
CATALOGUE = "research/heterogeneous-owner-assembly/CATALOGUE.json"
MOMENT = "research/complex-k492-owner-repair/vendor/multicold/engines/moment.py"

PINS = {
    SPEC: "8cb51f25a5da4a29d3783853025b73ff1f452429d4fdb30c599e598bcab0e71d",
    PLAN: "1dec4ca3af6d45d82286005cae4c5e56e7253adefb117d797da55c55c891af08",
    CATALOGUE: "8650a35d8292cf08711aac2d5d39e6e700010e6c7ce273b215e577c984b2ad07",
    MOMENT: "81cbc864e106418fc7854322746f72180cb8110ff39f74450a3b8d55a82c1482",
}

CALLS = 144
REPLICAS = 16
M_AMBIENT = 73
LIVE = 14336
EXCESS = 1856
HELPER_MASS = 3730
CLASS = 240
CAPACITY = {8: 672, 16: 448, 32: 448, 48: 448}
OLD_WIDTHS = {4: 56, 5: 32, 7: 30, 8: 122, 9: 240}
LOCAL_PAID = {1: 2412, 2: 418, 3: 432, 4: 142, 5: 82, 8: 8}
SELECTED_ROOT = 1675462676808103522925
CONCENTRATED_ROOT = 1682094870064815352349
WIDTH6_ROOT = 1760855940405956673857
WIDTH8_ROOT = 1759505297018543336747
WIDTH1_ROOT = 2596314688558574717225
TARGET = Fraction(1, 99)


def fail(message):
    raise SystemExit("FAIL: " + message)


def require(condition, message):
    if not condition:
        fail(message)


def load_json(rel):
    path = ROOT / rel
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == PINS[rel], "sha256 drift: " + rel)
    return json.loads(raw)


def load_moment():
    path = ROOT / MOMENT
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == PINS[MOMENT], "moment engine drift")
    spec = importlib.util.spec_from_file_location("width9_class_moment", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def histogram(counter):
    return {int(rank): int(count) for rank, count in sorted(counter.items()) if count}


def mass(counter):
    return sum(rank * count for rank, count in counter.items())


def capacity_total():
    return REPLICAS * sum(size * count for size, count in CAPACITY.items())


def fixed_capacity(drop, bin_rank=48):
    """Delete `drop` rank-1 children per call and return that rank as idle."""
    local = Counter(LOCAL_PAID)
    require(0 <= drop < local[1], "rank-1 deletion leaves the local profile")
    local[1] -= drop
    paid = Counter({rank: count * CALLS for rank, count in local.items()})
    idle_mass = capacity_total() - CALLS * (HELPER_MASS - drop)
    require(idle_mass > 0, "idle mass vanished")
    quotient, remainder = divmod(idle_mass, bin_rank)
    paid[bin_rank] += quotient
    if remainder:
        paid[remainder] += 1
    require(mass(paid) == M_AMBIENT * LIVE - 5120, "fixed capacity changed the deficit")
    require(max(paid) <= bin_rank, "idle exceeded the requested bin")
    return paid


def moment_bounds(profile, moment, saving):
    return moment.moment(histogram(profile), M_AMBIENT, LIVE, saving, False)


def rejects(profile, moment, saving):
    lower, upper = moment_bounds(profile, moment, saving)
    require(lower > 1, "moment lower bound did not clear 1")
    return lower, upper


def accepts(profile, moment, saving):
    lower, upper = moment_bounds(profile, moment, saving)
    require(upper < 1, "moment upper bound was not below 1")
    return lower, upper


def proposed_endpoint(profile, moment):
    """Decimal proposal from moment.certify, then exact adjacent signs."""
    items = histogram(profile)
    with localcontext() as ctx:
        ctx.prec = 70
        terms = [
            (Decimal(rank * count) / Decimal(M_AMBIENT * LIVE),
             (Decimal(M_AMBIENT) / Decimal(rank)).ln())
            for rank, count in items.items()
        ]
        low = Decimal(0)
        high = Decimal(".003")
        for _ in range(210):
            midpoint = (low + high) / 2
            bill = sum(weight * (midpoint * log_term).exp() for weight, log_term in terms)
            if bill < 1:
                low = midpoint
            else:
                high = midpoint
        numerator = int(((low + high) / 2 * 10**24).to_integral_value(rounding=ROUND_FLOOR))
    root = Fraction(numerator, 10**24)
    accepts(items, moment, root)
    rejects(items, moment, root + Fraction(1, 10**24))
    return numerator


def main():
    require(__debug__, "assertions must stay enabled; do not run under PYTHONOPTIMIZE or python -O")
    moment = load_moment()
    spec = load_json(SPEC)
    plan = load_json(PLAN)
    catalogue = load_json(CATALOGUE)

    selected = Counter({int(rank): count for rank, count in spec["expected"]["global_profile"].items()})
    require(spec["expected"]["provider_counts"] == {"gauge44": CALLS}, "provider count")
    require(spec["expected"]["live"] == LIVE, "live width")
    require(spec["expected"]["rank_mass"] == mass(selected), "published rank mass")
    require(M_AMBIENT * LIVE - mass(selected) == 5120, "selected deficit")
    published = Fraction(spec["expected"]["complex_lower"])
    require(published == Fraction(SELECTED_ROOT, 10**24), "published complex endpoint")

    registry = plan["provider_registry"]["gauge44"]
    local = Counter({int(rank): count for rank, count in registry["actual_paid_profile"].items()})
    require(dict(local) == LOCAL_PAID, "local paid profile")
    widths = Counter(registry["widths"])
    require(dict(widths) == OLD_WIDTHS, "registry width inventory")
    require(len(registry["widths"]) == 480, "helper count")
    require(mass(widths) == HELPER_MASS, "helper mass")
    require(mass(local) - HELPER_MASS == EXCESS, "paid-rank excess")
    calls = plan["per_call_widths"]
    require(len(calls) == 72, "T8 call count in the width plan")
    require(all(Counter(call["widths"]) == widths for call in calls), "call widths differ")

    idle = selected - Counter({rank: count * CALLS for rank, count in local.items()})
    require(all(count > 0 for count in idle.values()), "selected idle is not the global remainder")
    require(mass(idle) == capacity_total() - CALLS * HELPER_MASS, "capacity total")
    require(max(selected) == 48, "selected profile already uses a rank above 48")
    require(73 * 73 > 2 * 51 * 51 and 73 * 73 <= 2 * 52 * 52, "halving guard boundary")

    width8_inventory = {4: 56, 5: 32, 7: 30, 8: 122 + CLASS}
    width1_inventory = {1: CLASS, 4: 56, 5: 32, 7: 30, 8: 122}
    for interface in catalogue["interfaces"]:
        inventory = {int(width): count for width, count in interface["inventory"].items()}
        require(set(inventory) <= {4, 5, 7, 8, 9}, "catalogue width outside {4,5,7,8,9}")
        require(1 not in inventory and 6 not in inventory, "catalogue already has width 1 or 6")
        require(inventory != width8_inventory, "catalogue contains the width-8 edit")
        require(inventory != width1_inventory, "catalogue contains the width-1 edit")

    concentrated = fixed_capacity(0)
    width6 = fixed_capacity(2 * 122)
    width8 = fixed_capacity(CLASS)
    width1 = fixed_capacity(8 * CLASS)
    require(width8[48] == 5658 and width1[48] == 10698, "rank-48 idle counts")
    require(width8[1] == CALLS * (2412 - CLASS), "width-8 rank-1 count")
    require(width1[1] == CALLS * (2412 - 8 * CLASS), "width-1 rank-1 count")
    require(2412 - 8 * CLASS > 0, "width 1 exhausted the local rank-1 profile")

    selected_root = proposed_endpoint(selected, moment)
    concentrated_root = proposed_endpoint(concentrated, moment)
    width6_root = proposed_endpoint(width6, moment)
    width8_root = proposed_endpoint(width8, moment)
    width1_root = proposed_endpoint(width1, moment)
    require(selected_root == SELECTED_ROOT, "selected root changed")
    require(concentrated_root == CONCENTRATED_ROOT, "concentrated root changed")
    require(width6_root == WIDTH6_ROOT, "width-6 calibration root changed")
    require(width8_root == WIDTH8_ROOT, "width-8 root changed")
    require(width1_root == WIDTH1_ROOT, "width-1 root changed")
    require(SELECTED_ROOT < CONCENTRATED_ROOT < WIDTH8_ROOT < WIDTH6_ROOT < WIDTH1_ROOT,
            "root order")
    require(99 * WIDTH1_ROOT < 10**24, "width-1 relaxation reached 1/99")
    require(Fraction(WIDTH1_ROOT, 10**24 + WIDTH1_ROOT) < Fraction(1, 100),
            "ideal balanced cap reached 1/100")

    # One rank unit moved from rank 1 to rank 48 strictly lowers the exact
    # moment at every positive saving. Each extra unit of drop does that
    # 144 times, because 144/48 = 3. The width-1 histogram is therefore the
    # most favorable positive uniform drop, and it is enough to reject 1/99.
    require(48 > 1, "rank-48 concentration would not be cheaper than rank 1")
    for drop in range(0, 8 * CLASS + 1, CLASS):
        rejects(fixed_capacity(drop), moment, TARGET)

    for bin_rank in (49, 50, 51):
        relaxed = fixed_capacity(8 * CLASS, bin_rank)
        require(max(relaxed) <= 51, "bin left the halving range")
        rejects(relaxed, moment, TARGET)

    # Removing the class entirely is outside the positive-width contract.
    removed = fixed_capacity(9 * CLASS)
    require(2412 - 9 * CLASS == 252, "removal unexpectedly exhausted rank 1")
    rejects(removed, moment, TARGET)

    forged = Counter(width1)
    forged[1] += 1
    rejects(forged, moment, Fraction(WIDTH1_ROOT, 10**24))
    depleted = Counter(width1)
    depleted[48] -= 1
    require(proposed_endpoint(depleted, moment) != WIDTH1_ROOT,
            "depleted histogram kept the width-1 root")

    # Different contract: do not return the freed width as idle. One step
    # already accepts at 1/99, so the fixed-capacity return is the obstruction.
    retired = Counter(selected)
    retired[1] -= CALLS * CLASS
    require(retired[1] > 0, "retirement exhausted rank 1")
    require(M_AMBIENT * LIVE - mass(retired) == 5120 + CALLS * CLASS, "retired deficit")
    require(capacity_total() - CALLS * (HELPER_MASS - CLASS) - mass(idle) == CALLS * CLASS,
            "fixed-capacity idle does not exceed published idle by the retired mass")
    accepts(retired, moment, TARGET)

    print("PASS_WIDTH9_CLASS_NARROWING")
    print("width8_root", f"{WIDTH8_ROOT}/10^24")
    print("width1_root", f"{WIDTH1_ROOT}/10^24")
    print("width1_below_1/99", True)
    print("ideal_kappa_cap", f"{WIDTH1_ROOT}/{10**24 + WIDTH1_ROOT}")
    print("bins_49_through_51_reject_1/99", True)
    print("retired_one_step_accepts_1/99", True)


if __name__ == "__main__":
    main()
