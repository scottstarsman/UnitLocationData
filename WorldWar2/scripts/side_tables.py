#!/usr/bin/env python3
"""The losses and captures, unit strength and events tables (Scott, 22 December 2026: approved the non-geographic additions).

Files: data/losses_and_captures.csv, data/unit_strength.csv and data/events.csv, columns from schema/<name>.schema.json.
scripts/build.py writes a verbatim copy of each into build/. None of these rows is a location claim: they never feed
build/all_claims.csv, the command relations or the who_controls grid. scripts/validate.py checks the rows (check_all).
Standard library only.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

TABLES = {
    'losses_and_captures': {'id': 'loss_id', 'date': 'date'},
    'unit_strength': {'id': 'strength_id', 'date': 'as_of'},
    'events': {'id': 'event_id', 'date': 'date'},
}


def path(name):
    return os.path.join(common.ROOT, 'data', name + '.csv')


def header(name):
    return [f['name'] for f in common.load_schema(name)['fields']]


def sort_key(name, r):
    idc = TABLES[name]['id']
    rid = r.get(idc, '')
    digits = ''.join(ch for ch in rid if ch.isdigit())
    return (r.get(TABLES[name]['date'], ''), int(digits) if digits else 0, rid)


def check_all(units, places_by_id, vocabs, validate):
    """Header and field values from the schemas; ids unique; unit and place references exist; at least one reference per row,
    every reference id exists and is listed once; source_locator names only the row's references; rows sorted by date then id;
    table-specific rules (scope with personnel, equipment_json shape, a loss row names a category). Returns {name: rows}."""
    import build_references as br
    err = validate.err
    meta = {m['reference_id'] for m in br.read_meta()[1]} if os.path.isfile(br.META_CSV) else set()
    out = {}
    for name, spec in TABLES.items():
        where = 'data/%s.csv' % name
        sch = common.load_schema(name)
        fields = sch['fields']
        h_expected = [f['name'] for f in fields]
        if not os.path.isfile(path(name)):
            err(where, 'missing (schema/%s.schema.json)' % name)
            out[name] = []
            continue
        h, rows = common.read_rows(path(name))
        if h != h_expected:
            err(where, 'header %s != schema/%s.schema.json %s' % (h, name, h_expected))
            out[name] = []
            continue
        seen, prev, result = {}, None, []
        for i, r in enumerate(rows, start=2):
            w = '%s line %d' % (where, i)
            if len(r) != len(h):
                err(w, 'expected %d fields, found %d' % (len(h), len(r)))
                continue
            d = dict(zip(h, r))
            d['_where'] = w
            validate.check_row(w, d, fields, vocabs)
            rid = d[spec['id']]
            if rid in seen:
                err(w, 'duplicate %s %s (also on line %d)' % (spec['id'], rid, seen[rid]))
            seen[rid] = i
            key = sort_key(name, d)
            if prev is not None and key < prev:
                err(w, 'rows must be sorted by %s then %s' % (spec['date'], spec['id']))
            prev = key
            for col in ('reporting_unit_id', 'subject_unit_id', 'unit_id'):
                if d.get(col) and d[col] not in units:
                    err(w, '%s %s is not a unit_id of data/units.csv' % (col, d[col]))
            if d.get('place_id') and d['place_id'] not in places_by_id:
                err(w, 'place_id %s is not a place_id of data/places.csv' % d['place_id'])
            ids = br.parse_ids(d.get('reference_ids', ''))
            if not ids:
                err(w, 'reference_ids is empty: every row needs at least one reference')
            if len(ids) != len(set(ids)):
                err(w, 'reference_ids lists a reference twice')
            for x in ids:
                if x not in meta:
                    err(w, 'reference_ids: %s is not in data/references_meta.csv' % x)
            locs, bad = br.parse_locators(d.get('source_locator', ''))
            for b in bad:
                err(w, 'source_locator part %r is not "R###: page or section"' % b)
            for x in locs:
                if x not in ids:
                    err(w, 'source_locator names %s, which is not in reference_ids' % x)
            if name == 'unit_strength':
                if d.get('personnel') and not d.get('scope'):
                    err(w, 'personnel is given but scope is empty: set scope to whole_unit, sub_force or sector')
                if not d.get('personnel') and not d.get('equipment_json'):
                    err(w, 'a strength row needs personnel or equipment_json')
                if d.get('equipment_json'):
                    try:
                        eq = json.loads(d['equipment_json'])
                    except ValueError as e:
                        eq = None
                        err(w, 'equipment_json is not valid JSON (%s)' % e)
                    if eq is not None:
                        if not isinstance(eq, dict) or not eq:
                            err(w, 'equipment_json must be a non-empty JSON object')
                        else:
                            for k, v in eq.items():
                                if not isinstance(v, int) or isinstance(v, bool) or v < 0:
                                    err(w, 'equipment_json[%r] must be a non-negative integer' % k)
            result.append(d)
        out[name] = result
    return out


def cited_references():
    """Reference ids cited by any row of the three tables."""
    import build_references as br
    ids = set()
    for name in TABLES:
        if os.path.isfile(path(name)):
            for r in common.read_dicts(path(name))[1]:
                ids |= set(br.parse_ids(r.get('reference_ids', '')))
    return ids
