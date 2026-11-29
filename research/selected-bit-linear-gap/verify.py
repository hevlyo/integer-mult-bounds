#!/usr/bin/env python3
"""Exact pre-surcharge diagnostic gap for the selected PR589 bit profile.

The enclosure uses the Mercator series on the factors 1/2, 1/4 and 1/8,
composed by ln(ab) = ln a + ln b, then a Taylor exponential with an explicit
remainder. It does not import the retained moment engines, the base-two
atanh checker, or the prime-chain atanh pricer.

Douglas Colkitt's selected assembly and the PR589 expected profile are inputs.
This file adds an independent arithmetic check. Apache-2.0.
"""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TERMS = 80
EXP_TERMS = 16
M = 64
W = 28416
PROFILE = {
    1: 381024,
    2: 400416,
    3: 22752,
    4: 26880,
    5: 29376,
    6: 17376,
    7: 26784,
    42: 288,
}
ENDPOINT = Q(1733427039589844234749, 10**24)
GRID = Q(1, 10**24)
# One-ulp outward bracket of D/E - a at denominator 10^18.
GAP_LO = Q(5130210833478, 10**18)
GAP_HI = Q(5130210833479, 10**18)


class IV:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = Q(lo)
        self.hi = self.lo if hi is None else Q(hi)
        if self.lo > self.hi:
            raise ValueError("empty interval")

    def __add__(self, other):
        other = other if isinstance(other, IV) else IV(other)
        return IV(self.lo + other.lo, self.hi + other.hi)

    def __radd__(self, other):
        return self + other

    def __neg__(self):
        return IV(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-other if isinstance(other, IV) else -Q(other))

    def __mul__(self, other):
        other = other if isinstance(other, IV) else IV(other)
        products = (
            self.lo * other.lo,
            self.lo * other.hi,
            self.hi * other.lo,
            self.hi * other.hi,
        )
        return IV(min(products), max(products))

    def __rmul__(self, other):
        return self * other


def require(ok, message):
    if not ok:
        raise ValueError(message)


def expect_raise(name, function, text):
    try:
        function()
    except ValueError as exc:
        require(text in str(exc), name + " raised " + str(exc))
        return name
    raise ValueError(name + " was accepted")


def ln_one_minus(unit, terms):
    """ln(1-u) for 0<u<1. The partial sum is high; the geometric tail is low."""
    unit = Q(unit)
    require(0 < unit < 1, "ln(1-u) domain")
    total = Q(0)
    power = Q(1)
    for k in range(1, terms + 1):
        power *= unit
        total -= power / k
    tail = power * unit / ((terms + 1) * (1 - unit))
    return IV(total - tail, total)


def ln_one_plus(unit, terms):
    """ln(1+z) for 0<z<1. An even partial sum is low; the next term bounds it."""
    unit = Q(unit)
    require(0 < unit < 1 and terms % 2 == 0, "ln(1+z) domain")
    total = Q(0)
    power = Q(1)
    sign = 1
    for k in range(1, terms + 1):
        power *= unit
        total += Q(sign, 1) * power / k
        sign = -sign
    return IV(total, total + power * unit / (terms + 1))


def ln_integer(value):
    """ln of the integers that occur in the bit profile, from ln 2, ln(3/2), ln(5/4) and ln(7/8)."""
    require(value in (1, 2, 3, 4, 5, 6, 7, 42, 64), "unexpected logarithm argument")
    ln2 = -ln_one_minus(Q(1, 2), TERMS)
    if value == 1:
        return IV(0)
    if value == 2:
        return ln2
    if value == 4:
        return ln2 * 2
    if value == 64:
        return ln2 * 6
    if value == 3:
        return ln2 + ln_one_plus(Q(1, 2), TERMS)
    if value == 5:
        return ln2 * 2 + ln_one_plus(Q(1, 4), TERMS)
    if value == 6:
        return ln_integer(2) + ln_integer(3)
    if value == 7:
        return ln2 * 3 + ln_one_minus(Q(1, 8), TERMS)
    return ln_integer(6) + ln_integer(7)


def exp_interval(bound, terms):
    """exp on an interval inside [0, 1), Taylor polynomial plus a geometric remainder."""
    require(bound.lo >= 0 and bound.hi < 1, "exp domain")

    def series(point):
        total = term = Q(1)
        for k in range(1, terms + 1):
            term *= point / k
            total += term
        tail = term * point / (terms + 1) / (1 - point)
        return total, total + tail

    lower, _ = series(bound.lo)
    _, upper = series(bound.hi)
    return IV(lower, upper)


def child_log(width, rank):
    require(0 < rank < width, "child rank")
    gap = ln_integer(width) - ln_integer(rank)
    require(gap.lo > 0, "nonpositive log ratio")
    return gap


def energy(profile, width):
    total = IV(0)
    for rank, count in profile.items():
        require(count > 0, "nonpositive count")
        total += (count * rank) * child_log(width, rank)
    require(total.lo > 0, "nonpositive energy")
    return total


def moment(profile, width, roles, saving, surcharge):
    total = IV(0)
    for rank, count in profile.items():
        weight = Q(rank * count, width * roles)
        total += weight * exp_interval(child_log(width, rank) * saving, EXP_TERMS)
    if surcharge:
        children = sum(profile.values())
        charge = Q(32 * width * children, 10**16 * roles)
        total += charge * exp_interval(ln_integer(width) * saving, EXP_TERMS)
    return total


def diagnostic(profile, width, roles, saving):
    mass = sum(rank * count for rank, count in profile.items())
    deficit = width * roles - mass
    require(deficit > 0, "nonpositive deficit")
    spanned = energy(profile, width)
    ratio = IV(Q(deficit) / spanned.hi, Q(deficit) / spanned.lo)
    return {"mass": mass, "deficit": deficit, "energy": spanned, "ratio": ratio, "gap": ratio - saving}


def formula_deficit(copies, width_factor, constant):
    """T(2Kv - L*cst) with the assembly's T=32, K=4 and L equal to the copy count."""
    return 32 * (2 * 4 * width_factor - copies * constant)


def shift_upper(profile, width, roles, saving, spanned):
    """Upper bound on how far the positive bad-residue charge can move the root.

    Inherited bracket: the charged root lies in (saving, saving + 10^-24),
    which this file also checks. exp(y) < 1/(1-y) for 0<y<1, and the
    unsurcharged derivative exceeds E/(m W) because every (m/r)^a > 1.
    """
    children = sum(profile.values())
    scale = Q(32 * width * children, 10**16 * roles)
    y = ln_integer(width) * (saving + GRID)
    require(0 < y.hi < 1, "surcharge exponent")
    charge = scale / (1 - y.hi)
    derivative = spanned.lo / (width * roles)
    return charge / derivative


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_inputs():
    expected_path = ROOT / "research/e8-bit-p111-tuned/tune/EXPECTED.json"
    assembly_path = ROOT / "research/community-frontier1094-audit/ASSEMBLY.json"
    require(sha256(expected_path) == "b9f0e5ca038abe837b0007c8fe006f366a6f02009244ac57705a8a200e2301f4", "EXPECTED pin")
    require(sha256(assembly_path) == "1122cb3a575f8c788345fc1bf4c108ac7c3250fb81a5988671f5eb04b3ab3045", "ASSEMBLY pin")
    expected = json.loads(expected_path.read_text())
    assembly = json.loads(assembly_path.read_text())
    nine = expected["nine"]
    profile = {int(rank): count for rank, count in nine["profile"].items()}
    require(profile == PROFILE, "nine-stage histogram")
    require(nine["bit"]["live"] == W and nine["bit"]["rank_mass"] == 1808352, "bit ledger")
    require(nine["bit"]["maxchild"] == 42 and nine["bit_lower"] == str(ENDPOINT), "bit endpoint citation")
    word = expected["word"]
    require(word["v"] == 111 and word["decoder_constant"] == 63, "word parameters")
    require(word["copy_ranks"] == [7] * 9, "nine copy ranks")
    supplier = assembly["bit_supplier"]
    require(supplier["derived_deficit"] == 10272, "assembly deficit")
    require(supplier["git_blob_sha1"] == "e293ddc557742637f9f679f083a1a282d87b1b13", "expected blob")
    require(supplier["word"]["v"] == 111 and supplier["word"]["decoder_constant"] == 63, "assembly word")
    require(supplier["word"]["copy_ranks"] == [7] * 9, "assembly copies")
    require(assembly["surcharge_model"] == {"complex": False, "bit": True}, "surcharge model")
    require(Q(assembly["bit_lower"]) == ENDPOINT, "assembly bit endpoint")
    require(assembly["binding"] == "complex", "complex side binds")
    bit_moments = [row for row in assembly["moments"] if row["side"] == "bit"]
    require(len(bit_moments) == 2, "two bit endpoints")
    require(bit_moments[0]["surcharge"] and bit_moments[1]["surcharge"], "charged bit moments")
    require(Q(bit_moments[0]["endpoint"]) == ENDPOINT and bit_moments[0]["accept"], "accepting endpoint")
    require(Q(bit_moments[1]["endpoint"]) == ENDPOINT + GRID and not bit_moments[1]["accept"], "rejecting endpoint")
    return diagnostic(profile, M, W, ENDPOINT)


def prove_ln2_by_integrals():
    """Chord and tangent bounds that do not use the Mercator series.

    ln 2 > 2(2-1)/(2+1) = 2/3 because 1/t is strictly convex.
    Two trapezoids give ln 2 < 17/24.
    """
    lower = Q(2, 3)
    upper = Q(7, 24) + Q(5, 12)
    require(upper == Q(17, 24), "trapezoid arithmetic")
    enclosed = ln_integer(2)
    require(lower < enclosed.lo and enclosed.hi < upper, "ln 2 left the integral bounds")
    require(enclosed.hi - enclosed.lo < Q(1, 10**20), "ln 2 enclosure is not tight")


def toy_controls():
    prove_ln2_by_integrals()
    profile = {1: 2, 2: 1}
    # D = 4*2 - 4 = 4 and E = 6 ln 2, so D/E = 2/(3 ln 2) is inside (16/17, 1).
    low = diagnostic(profile, 4, 2, Q(16, 17))
    high = diagnostic(profile, 4, 2, 1)
    require(low["gap"].lo > 0, "toy lower endpoint")
    require(high["gap"].hi < 0, "toy upper endpoint")
    require(low["ratio"].lo > Q(16, 17) and low["ratio"].hi < 1, "toy ratio")


def failure_controls():
    names = []
    names.append(expect_raise("rank_equals_width", lambda: child_log(M, M), "child rank"))
    names.append(expect_raise(
        "gap_not_positive",
        lambda: require(diagnostic(PROFILE, M, W, Q(2, 1000))["gap"].lo > 0, "gap not positive"),
        "gap not positive",
    ))
    short = dict(PROFILE)
    short.pop(42)
    mass = sum(rank * count for rank, count in short.items())
    names.append(expect_raise(
        "dropped_rank_42",
        lambda: require(M * W - mass == 10272, "deficit changed"),
        "deficit changed",
    ))
    names.append(expect_raise(
        "tampered_decoder",
        lambda: require(formula_deficit(9, 111, 64) == M * W - 1808352, "formula mismatch"),
        "formula mismatch",
    ))
    names.append(expect_raise(
        "uncharged_model",
        lambda: require({"complex": False, "bit": False} == {"complex": False, "bit": True}, "surcharge"),
        "surcharge",
    ))
    return names


def main():
    toy_controls()
    report = load_inputs()
    require(report["mass"] == 1808352, "rank mass")
    require(report["deficit"] == 10272, "mass deficit")
    require(report["deficit"] == formula_deficit(9, 111, 63), "word formula")
    gap = report["gap"]
    scale = 10**18
    outward_lo = (gap.lo.numerator * scale) // gap.lo.denominator
    outward_hi = -((-gap.hi.numerator * scale) // gap.hi.denominator)
    require((outward_lo, outward_hi) == (5130210833478, 5130210833479), "gap left the locked ulp")
    require(GAP_LO < gap.lo and gap.hi < GAP_HI, "gap touches the locked endpoint")
    require(GAP_HI - GAP_LO == Q(1, scale), "locked bracket is one ulp")
    accepted = moment(PROFILE, M, W, ENDPOINT, True)
    rejected = moment(PROFILE, M, W, ENDPOINT + GRID, True)
    require(accepted.hi < 1 < rejected.lo, "charged endpoint signs")
    moved = shift_upper(PROFILE, M, W, ENDPOINT, report["energy"])
    require(moved * 1000 < gap.lo, "surcharge could explain the diagnostic gap")
    failures = failure_controls()
    print(json.dumps({
        "status": "PASS_SELECTED_BIT_LINEAR_GAP",
        "profile_source": "research/e8-bit-p111-tuned/tune/EXPECTED.json nine.profile",
        "width": M,
        "roles": W,
        "rank_mass": report["mass"],
        "deficit": report["deficit"],
        "endpoint": str(ENDPOINT),
        "gap_locked": [str(GAP_LO), str(GAP_HI)],
        "charged_endpoint_below_one": accepted.hi < 1,
        "next_grid_above_one": rejected.lo > 1,
        "surcharge_shift_below_gap_over_1000": moved * 1000 < gap.lo,
        "failure_controls": failures,
        "kappa": "unchanged",
        "method": "Mercator factors 1/2, 1/4, 1/8 with explicit tails; Taylor exponential; no atanh and no imported moment engine",
    }, indent=2))


if __name__ == "__main__":
    main()
