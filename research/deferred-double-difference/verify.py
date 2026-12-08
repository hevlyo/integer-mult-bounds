#!/usr/bin/env python3
"""Charged double-difference readout on the universal dirty connector.

The fixed alphabet's paired-readout rule is extended by one family: an output
mask may be the sum of two prefix differences, implemented as four complete
A calls. Those calls are not fused and are not free. This checker recomputes
the three-source obstruction, the five-source ten-toggle surcharge, and one
dirty replay. It does not import the predecessor census.

SPDX-License-Identifier: Apache-2.0
"""

from collections import Counter
from itertools import combinations, product


def require(condition, message):
    if not condition:
        raise ValueError(message)


def expect_value_error(func, text):
    try:
        func()
    except ValueError as exc:
        require(text in str(exc), ("control rejected with an unexpected message", str(exc)))
        return
    raise ValueError("control failed to reject: " + text)


def endpoint_matchings(points):
    """Each perfect matching once, always pairing the least unused point."""
    if not points:
        yield ()
        return
    first = points[0]
    for partner in points[1:]:
        remaining = tuple(point for point in points if point != first and point != partner)
        for tail in endpoint_matchings(remaining):
            yield ((first, partner),) + tail


def matching_word(pairs, source_count):
    word = [None] * (2 * source_count)
    for label, (left, right) in enumerate(sorted(pairs)):
        word[left] = label
        word[right] = label
    return tuple(word)


def prefix_states(word):
    states = [0]
    for label in word:
        states.append(states[-1] ^ (1 << label))
    return states


def difference_count(states):
    """Number of distinct prefix differences, including zero."""
    seen = 0
    for left in states:
        for right in states:
            seen |= 1 << (left ^ right)
    return seen.bit_count(), seen


def even_subset_sizes(prefixes, source_count):
    """Minimum even subset size realizing each nonzero mask, or None."""
    points = tuple(sorted(set(prefixes)))
    size_of = {}
    for size in (2, 4, 6, 8, 10):
        if len(points) < size:
            break
        for subset in combinations(points, size):
            mask = 0
            for point in subset:
                mask ^= point
            if mask and mask not in size_of:
                size_of[mask] = size
    sizes = []
    width = 1 << source_count
    for mask in range(1, width):
        sizes.append(size_of.get(mask))
    return sizes


def dot(value, mask):
    return (value & mask).bit_count() & 1


def replay(word, at_boundary, masks, connector, source, output):
    """Identity maps at length 1. `at_boundary` maps a boundary to mask ids."""
    targets = {mask: output for mask in masks}
    connector_state = connector
    for mask in at_boundary.get(0, ()):
        targets[mask] ^= connector_state
    for step, label in enumerate(word):
        connector_state ^= (source >> label) & 1
        for mask in at_boundary.get(step + 1, ()):
            targets[mask] ^= connector_state
    return connector_state, targets


def boundaries_for(states, points):
    return [states.index(point) for point in points]


def cheapest_reads(states, source_count):
    """One minimum even-subset schedule, as boundary lists per nonzero mask."""
    points = tuple(sorted(set(states)))
    chosen = {}
    for size in (2, 4, 6, 8, 10):
        if len(points) < size:
            break
        for subset in combinations(points, size):
            mask = 0
            for point in subset:
                mask ^= point
            if mask and mask not in chosen:
                chosen[mask] = boundaries_for(states, subset)
    width = 1 << source_count
    require(all(mask in chosen for mask in range(1, width)), "schedule missed a mask")
    return chosen


def invert_reads(reads):
    at_boundary = {}
    for mask, boundaries in reads.items():
        for boundary in boundaries:
            at_boundary.setdefault(boundary, []).append(mask)
    return at_boundary


def check_dirty_schedule(word, reads, source_count):
    width = 1 << source_count
    masks = tuple(range(1, width))
    at_boundary = invert_reads(reads)
    for source in range(width):
        for connector in (0, 1):
            final_connector, targets = replay(
                word, at_boundary, masks, connector, source, 1)
            require(final_connector == connector, "connector was not restored")
            for mask in masks:
                require(
                    targets[mask] == 1 ^ dot(source, mask),
                    "dirty readout mismatch for mask %s" % mask)


def three_source_census():
    """Tiny instance: length 4 cannot cover, length 6 can with paired reads."""
    length_counts = {}
    full_covers = {}
    max_nonzero = {}
    for length in (2, 4, 6):
        restored = 0
        covered = 0
        best_nonzero = 0
        for word in product(range(3), repeat=length):
            states = prefix_states(word)
            if states[-1] != 0:
                continue
            if any(word.count(label) % 2 for label in range(3)):
                continue
            restored += 1
            sizes = even_subset_sizes(states, 3)
            nonzero = sum(size is not None for size in sizes)
            best_nonzero = max(best_nonzero, nonzero)
            if all(size is not None for size in sizes) and all(label in word for label in range(3)):
                covered += 1
        length_counts[length] = restored
        full_covers[length] = covered
        max_nonzero[length] = best_nonzero
    require(length_counts == {2: 3, 4: 21, 6: 183}, ("3-source restored counts", length_counts))
    require(full_covers == {2: 0, 4: 0, 6: 90}, ("3-source full covers", full_covers))
    require(max_nonzero[4] == 3, ("length-4 coverage", max_nonzero[4]))
    positive = (0, 1, 0, 1, 2, 2)
    positive_sizes = even_subset_sizes(prefix_states(positive), 3)
    require(positive_sizes == [2, 2, 2, 2, 2, 2, 2], positive_sizes)
    check_dirty_schedule(positive, cheapest_reads(prefix_states(positive), 3), 3)

    def accept_monochrome():
        sizes = even_subset_sizes(prefix_states((0, 0, 0, 0)), 3)
        require(all(size is not None for size in sizes), "monochrome length-4 word is not universal")

    expect_value_error(accept_monochrome, "monochrome")


def five_source_census():
    expected_differences = {
        16: 42, 19: 120, 21: 180, 22: 56, 23: 45, 24: 220, 26: 110, 28: 150, 31: 22}
    difference_histogram = Counter()
    extra_histogram = Counter()
    size_histogram = Counter()
    attain = 0
    total = 0
    witness = None
    for pairs in endpoint_matchings(tuple(range(10))):
        word = matching_word(pairs, 5)
        states = prefix_states(word)
        require(states[-1] == 0, "pairing failed restoration")
        covered, _bits = difference_count(states)
        difference_histogram[covered] += 1
        sizes = even_subset_sizes(states, 5)
        require(all(size is not None for size in sizes), ("uncovered pairing", word))
        extra = sum(size - 2 for size in sizes)
        extra_histogram[extra] += 1
        for size in sizes:
            if size > 2:
                size_histogram[size] += 1
        if extra == 2:
            attain += 1
            require(sizes.count(4) == 1 and sizes.count(2) == 30, sizes)
        total += 1
        if witness is None and word == (0, 1, 2, 0, 3, 1, 4, 2, 3, 4):
            witness = (word, states, sizes, extra)
    require(total == 945, total)
    require(dict(difference_histogram) == expected_differences, dict(difference_histogram))
    require(dict(extra_histogram) == {
        2: 22, 8: 150, 12: 110, 16: 220, 18: 45, 20: 56, 22: 180, 26: 120, 34: 42,
    }, dict(extra_histogram))
    require(dict(size_histogram) == {4: 8177, 6: 42}, dict(size_histogram))
    require(attain == 22, attain)
    require(witness is not None, "canonical ten-toggle word missing from the census")
    word, states, sizes, extra = witness
    require(extra == 2 and sizes[21 - 1] == 4, sizes)
    _covered, bits = difference_count(states)
    missing = [mask for mask in range(32) if not (bits >> mask) & 1]
    require(missing == [21], missing)
    reads = cheapest_reads(states, 5)
    require(len(reads[21]) == 4, reads[21])
    require(all(len(reads[mask]) == 2 for mask in range(1, 32) if mask != 21), "paired mask length")
    check_dirty_schedule(word, reads, 5)

    def three_reads():
        broken = dict(reads)
        broken[21] = reads[21][:3]
        check_dirty_schedule(word, broken, 5)

    expect_value_error(three_reads, "dirty readout mismatch")
    twelve = (2, 0, 2, 1, 2, 0, 3, 1, 4, 2, 3, 4)
    twelve_count, twelve_bits = difference_count(prefix_states(twelve))
    require(twelve_count == 32 and twelve_bits == (1 << 32) - 1, twelve_count)
    return extra_histogram[2]


def main():
    three_source_census()
    attained = five_source_census()
    # 10 source calls + 62 paired reads + one extra pair for the size-4 mask.
    queries = 10 + 62 + 2
    require(attained == 22 and queries == 74, (attained, queries))
    print(
        "PASS_DEFERRED_DOUBLE_DIFFERENCE"
        " three_length4_covers=0 five_pairings=945"
        " min_extra_reads=2 attained_by=22 queries=74"
        " size4_masks=8177 size6_masks=42"
    )


if __name__ == "__main__":
    main()
