#!/usr/bin/env python3
"""Pending-axis binding does not follow from the selected PR1094 owner audit.

The composed owner checker is research/t16-owner-audit-seed67/verify.py, as
loaded by research/community-batch1099-audit/check_frontier1094.py. The chart
predicate is the port-basis lookup in research/gauge44-slots-t16/t16/indep16.py,
which is byte-identical to t16/indep16.py in the selected upstream archive.

Standard library only. Inputs are read-only. Checks are ordinary conditionals,
so they stay active when Python assertions are disabled.
"""
import copy
import gzip
import hashlib
import importlib.util
import json
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
H, M, V = 9, 73, 112
SENTINEL = 1 << 80
HOSTED = (0, 0, 0)  # child, port, axis index
UNHOSTED = (10, 0, 0)
MARKER = 'PASS_PENDING_AXIS_TOKEN_GAP'

BASIS_SNIPPET = (
    'zero = next(i for i in range(H) if not (q >> i & 1))\n'
    '        correction = q ^ (1 << zero)\n'
    '        axes = list(range(H))\n'
    '        axes[0], axes[zero] = axes[zero], axes[0]\n'
    '        frame = [(1 << i) ^ (correction if correction >> i & 1 else 0) '
    'for i in axes] + [1 << i for i in range(H, M)]'
)
CHART_SNIPPET = 'occupied = [frame.index(x) for x in pending[offset:offset + width]]'
BINDING_SNIPPET = (
    "require([frame[i] for i in permutation[:width]] == pending[offset:offset + width], "
    "'pending-axis binding')"
)


class GapError(Exception):
    pass


def need(ok, message):
    if not ok:
        raise GapError(message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == '.gz' else raw)


def load_owners():
    path = ROOT / 'research/t16-owner-audit-seed67/verify.py'
    spec = importlib.util.spec_from_file_location('pinned_t16_owner_audit', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def pin_inputs():
    rows = json.loads((HERE / 'SOURCES.json').read_text())['files']
    pinned = []
    for row in rows:
        if row['usage'] != 'input':
            continue
        path = ROOT / row['path']
        digest = sha256(path)
        need(digest == row['sha256'], 'input hash drift: ' + row['path'])
        pinned.append(row['path'])
    need(len(pinned) == 11, 'input pin count')


def bind_sources():
    chart = (ROOT / 'research/gauge44-slots-t16/t16/indep16.py').read_text()
    need('V, H, M, T, R = 112, 9, 73, 16, 504' in chart, 'chart dimension pin')
    need(BASIS_SNIPPET in chart, 'port-basis formula pin')
    need(CHART_SNIPPET in chart, 'frame lookup pin')
    need(BINDING_SNIPPET in chart, 'pending-axis binding pin')
    archive = ROOT / 'research/complex-t16-rare-pattern-exchanges/upstream1087.tar.gz'
    with tarfile.open(archive) as bundle:
        member = bundle.extractfile('t16/indep16.py').read()
    need(member == chart.encode(), 'upstream t16/indep16.py differs from the pinned checker')
    composition = (ROOT / 'research/community-batch1099-audit/check_frontier1094.py').read_text()
    need("ROOT/'research/t16-owner-audit-seed67/verify.py'" in composition, 'owner checker import')
    need('a.audit(' in composition and 'a.controls(' in composition, 'composed owner checks')
    need('orthogonal_axes' not in composition and 'frame.index' not in composition,
         'composition unexpectedly consults axis identity')


def port_frames(phases, ports):
    masks = [recipe['q'] for recipe in phases['recipes']]
    need(masks == list(ports), 'phase q masks differ from the canonical port list')
    need([recipe['port'] for recipe in phases['recipes']] == list(range(V)), 'phase port order')
    frames = []
    for q in masks:
        zero = next(i for i in range(H) if not (q >> i & 1))
        correction = q ^ (1 << zero)
        order = list(range(H))
        order[0], order[zero] = order[zero], order[0]
        frame = [(1 << i) ^ (correction if correction >> i & 1 else 0) for i in order]
        frame += [1 << i for i in range(H, M)]
        need(len(frame) == M, 'basis width')
        need(all((x & y).bit_count() % 2 == int(i == j)
                 for i, x in enumerate(frame) for j, y in enumerate(frame)),
             'nonorthogonal owner basis')
        need(SENTINEL not in frame, 'sentinel collides with a port basis')
        frames.append(frame)
    return frames


def occupancy(roles):
    end = defaultdict(int)
    for role in roles:
        key = (role['child'], role['port'])
        end[key] = max(end[key], role['offset'] + role['width'])
    return end


def census(phases, end):
    saturated = unhosted = partial = 0
    unhosted_ports = []
    for port, recipe in enumerate(phases['recipes']):
        for child, item in enumerate(recipe['idle_children']):
            rank = len(item['orthogonal_axes'])
            used = end[(child, port)]
            need(used <= rank, 'occupied prefix exceeds declared axes')
            if used == rank and rank:
                saturated += 1
            elif used == 0 and rank:
                unhosted += 1
                unhosted_ports.append((child, port, rank))
            elif used:
                partial += 1
    need(partial == 0, 'a proper nonempty idle tail exists')
    need(unhosted == 21 and [row[:2] for row in unhosted_ports] == [(10, port) for port in range(21)],
         'unhosted bins are not exactly child 10 ports 0 through 20')
    return dict(saturated_bins=saturated, unhosted_bins=unhosted, partial_bins=partial,
                unhosted_child=10, unhosted_ports=list(range(21)),
                unhosted_rank=unhosted_ports[0][2])


def chart_scan(phases, frames, roles):
    seen = {}
    failures = []
    for role in roles:
        key = (role['port'], role['child'], role['offset'], role['width'])
        if key in seen:
            continue
        pending = [int(x) for x in phases['recipes'][role['port']]['idle_children'][role['child']]['orthogonal_axes']]
        frame = frames[role['port']]
        width = role['width']
        occupied_axes = pending[role['offset']:role['offset'] + width]
        try:
            occupied = [frame.index(x) for x in occupied_axes]
        except ValueError as exc:
            failures.append(dict(port=role['port'], child=role['child'], offset=role['offset'],
                                 width=width, error=str(exc)))
            seen[key] = False
            continue
        spectators = [i for i in range(M) if i not in occupied][:H - width]
        permutation = occupied + spectators + [i for i in range(M) if i not in occupied and i not in spectators]
        bound = (len(occupied) == width and len(set(occupied + spectators)) == H
                 and sorted(permutation) == list(range(M))
                 and [frame[i] for i in permutation[:width]] == occupied_axes)
        if not bound:
            failures.append(dict(port=role['port'], child=role['child'], offset=role['offset'],
                                 width=width, error='pending-axis binding'))
        seen[key] = bound
    passed = sum(seen.values())
    return dict(unique_charts=len(seen), passed=passed, failures=failures)


def owner_pass(owners, template, phases, widths, local, roles, plan, idle):
    geo = owners.geometry(template, phases)
    owned = owners.audit(geo, widths, local, roles, plan, idle, 16)
    controls = owners.controls(geo, widths, local, roles, plan, idle, 16)
    return geo, owned, controls


def replace_axis(phases, child, port, index):
    mutant = copy.deepcopy(phases)
    axes = mutant['recipes'][port]['idle_children'][child]['orthogonal_axes']
    old = int(axes[index])
    need(old != SENTINEL and SENTINEL not in map(int, axes), 'sentinel already present')
    axes[index] = SENTINEL
    return mutant, old


def main():
    pin_inputs()
    bind_sources()
    owners = load_owners()
    template = read_json(ROOT / owners.TEMPLATE)
    phases = read_json(ROOT / owners.PHASES)
    word = read_json(owners.WORD)
    package = ROOT / 'research/complex-t16-rare-pattern-exchanges'
    spec = read_json(package / 'data/SPEC.json')
    plan = read_json(package / 'data/PLAN.json')
    roles = read_json(package / 'data/OWNERS.json.gz')
    canonical = read_json(ROOT / 'research/community-k492-audit/pr622/replay/baseline558/complex-global/base/split-centres/CANONICAL-WORD.json.gz')
    frames = port_frames(phases, canonical['ports'])
    widths = owners.word_widths(word)
    local = owners.as_profile(word['report']['local_profile'])
    idle = owners.as_profile(spec['expected']['idle_remainder_profile'])
    end = occupancy(roles)
    bins = census(phases, end)

    published_geo, published, published_controls = owner_pass(
        owners, template, phases, widths, local, roles, plan, idle)
    published_charts = chart_scan(phases, frames, roles)
    need(published_charts['failures'] == [] and published_charts['passed'] == 17819, 'published charts')
    need(published['roles'] == 69120 and published['deficit'] == 5120
         and published['cross_replica_roles'] == 57480, 'published owner audit')
    need(published_geo['x2_child_ports'] == 2016 and published_geo['rank'][0] == 16, 'published geometry')
    control_rows = [(row['name'], row['rejected_by']) for row in published_controls]
    need(control_rows == [
        ('drop_role', 'R1'), ('narrow_width', 'R2'), ('duplicate_helper', 'R2'),
        ('private_family', 'R3'), ('active_pair', 'R3'), ('family_collision', 'R4'),
        ('past_idle_sweep', 'R5'), ('overlap', 'R6'), ('prefix_gap', 'R6'),
        ('claimed_idle_tampered', 'R7'), ('plan_window_truncated', 'X1'),
    ], 'published owner controls')

    child, port, index = HOSTED
    need(end[(child, port)] == len(phases['recipes'][port]['idle_children'][child]['orthogonal_axes']) == 16,
         'hosted bin is not rank-saturated')
    readers = [role for role in roles
               if (role['child'], role['port']) == (child, port)
               and role['offset'] <= index < role['offset'] + role['width']]
    need(Counter(role['width'] for role in readers) == Counter({8: 14, 9: 2}), 'hosted readers')
    hosted_phases, old = replace_axis(phases, child, port, index)
    need(old == 13 and old in frames[port], 'published hosted token is not the expected basis vector')
    hosted_geo, hosted_owned, hosted_controls = owner_pass(
        owners, template, hosted_phases, widths, local, roles, plan, idle)
    need(hosted_owned == published and hosted_geo['x2_child_ports'] == 2016
         and hosted_geo['rank'][child] == 16, 'hosted token changed the owner audit')
    need([(row['name'], row['rejected_by']) for row in hosted_controls] == control_rows,
         'hosted token changed owner controls')
    hosted_charts = chart_scan(hosted_phases, frames, roles)
    need(hosted_charts['unique_charts'] == 17819 and hosted_charts['passed'] == 17817, 'hosted chart count')
    need(hosted_charts['failures'] == [
        dict(port=0, child=0, offset=0, width=8, error=f'{SENTINEL} is not in list'),
        dict(port=0, child=0, offset=0, width=9, error=f'{SENTINEL} is not in list'),
    ], 'hosted chart rejection')
    need(published_geo['place'][child] == (1, 0), 'hosted child place')

    uchild, uport, uindex = UNHOSTED
    need(end[(uchild, uport)] == 0 and bins['unhosted_rank'] == 48, 'unhosted boundary bin')
    unhosted_phases, unhosted_old = replace_axis(phases, uchild, uport, uindex)
    unhosted_geo, unhosted_owned, unhosted_controls = owner_pass(
        owners, template, unhosted_phases, widths, local, roles, plan, idle)
    need(unhosted_owned == published and unhosted_geo['x2_child_ports'] == 2016, 'unhosted token changed the owner audit')
    need([(row['name'], row['rejected_by']) for row in unhosted_controls] == control_rows,
         'unhosted token changed owner controls')
    unhosted_charts = chart_scan(unhosted_phases, frames, roles)
    need(unhosted_charts == published_charts, 'unhosted token became visible to a hosted chart')

    duplicate = copy.deepcopy(phases)
    sibling = int(duplicate['recipes'][0]['idle_children'][1]['orthogonal_axes'][0])
    need(sibling != 13 and sibling in frames[0], 'sibling token is not a basis vector')
    duplicate['recipes'][0]['idle_children'][0]['orthogonal_axes'][0] = sibling
    try:
        owners.geometry(template, duplicate)
    except owners.Reject as exc:
        need(str(exc) == 'X2: children [0, 1, 14] share axes at port 0', 'duplicate rejection')
    else:
        raise GapError('in-family duplicate was accepted')

    receipt = dict(
        status=MARKER,
        obligation='pending-axis binding',
        hosted_edit=dict(child=0, port=0, pair=1, side=0, index=0, old=13,
                         frame_index=frames[0].index(13), sentinel=SENTINEL,
                         roles=16, width_counts={'8': 14, '9': 2},
                         owner_audit='accepted', chart_keys_rejected=2),
        unhosted_edit=dict(child=10, port=0, index=0, old=unhosted_old, sentinel=SENTINEL,
                           rank=48, occupied_prefix=0, owner_audit='accepted',
                           hosted_charts='unchanged'),
        published=dict(roles=69120, deficit=5120, cross_replica_roles=57480,
                       x2_child_ports=2016, unique_charts=17819, owner_controls=11),
        bins=bins,
        kappa_change=None,
    )
    print(MARKER)
    print(json.dumps(receipt, sort_keys=True))


if __name__ == '__main__':
    try:
        main()
    except GapError as exc:
        raise SystemExit('FAIL_PENDING_AXIS_TOKEN_GAP: ' + str(exc)) from exc
