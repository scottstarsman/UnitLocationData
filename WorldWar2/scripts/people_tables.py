#!/usr/bin/env python3
"""Staff appointments, person activities and person identity links (approved 28 December 2026).

Files:
  data/staff_appointments.csv      (SA0001+)
  data/person_activities.csv       (PA0001+)
  data/person_identity_links.csv   (person_id_a, person_id_b)

Columns come from schema/<name>.schema.json. scripts/build.py writes a verbatim copy of each
into build/. None of these rows is a location claim: they never feed build/all_claims.csv,
command relations or the who_controls grid. scripts/validate.py checks all three via check_all.
Standard library only.
"""
from collections import defaultdict
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

TABLES = ('staff_appointments', 'person_activities', 'person_identity_links')

STAFF_RE = re.compile(r'^SA\d{4,}$')
ACTIVITY_RE = re.compile(r'^PA\d{4,}$')
PERSON_RE = re.compile(r'^PE\d{4,}$')
GROUP_RE = re.compile(r'^G\d{3,}$')
TIME_RE = re.compile(r'^([01]\d|2[0-3]):[0-5]\d$')

# Exclusive staff posts: one preferred holder per (unit_id, staff_role) at a time.
EXCLUSIVE_STAFF_ROLES = {
    'chief_of_staff',
    'operations_officer',
    'intelligence_officer',
    'quartermaster',
    'personnel_officer',
    'adjutant',
}


def path(name):
    return os.path.join(common.ROOT, 'data', name + '.csv')


def header(name):
    return [f['name'] for f in common.load_schema(name)['fields']]


def _date(s):
    if not s:
        return None
    try:
        return datetime.datetime.strptime(s, '%Y-%m-%d').date()
    except ValueError:
        return None


def _id_num(s, prefix):
    return int(s[len(prefix):]) if s.startswith(prefix) and s[len(prefix):].isdigit() else None


def _check_refs_and_locator(w, d, ref_ids, br, err):
    ids = br.parse_ids(d.get('reference_ids', ''))
    if not ids:
        err(w, 'reference_ids is empty: every row needs at least one reference')
    if len(ids) != len(set(ids)):
        err(w, 'reference_ids lists a reference twice')
    for x in ids:
        if x not in ref_ids:
            err(w, 'reference_ids: %s is not in data/references_meta.csv' % x)
    loc_text = (d.get('source_locator') or '').strip()
    if not loc_text:
        err(w, 'source_locator is blank: every row requires a cited page or section')
        return
    locs, bad = br.parse_locators(loc_text)
    for b in bad:
        err(w, 'source_locator part %r is not "R###: page or section"' % b)
    for x in locs:
        if x not in ids:
            err(w, 'source_locator names %s, which is not in reference_ids' % x)
    if not locs and not bad:
        err(w, 'source_locator has no valid "R###: ..." citation')


def _check_staff_appointments(units, people_by_id, vocabs, ref_ids, validate, br):
    err = validate.err
    where = 'data/staff_appointments.csv'
    p = path('staff_appointments')
    sch = common.load_schema('staff_appointments')
    fields = sch['fields']
    h_expected = [f['name'] for f in fields]
    if not os.path.isfile(p):
        err(where, 'missing (schema/staff_appointments.schema.json)')
        return []
    h, rows = common.read_rows(p)
    if h != h_expected:
        err(where, 'header %s != schema/staff_appointments.schema.json %s' % (h, h_expected))
        return []

    staff_roles = vocabs['staff_role']['values']
    start_bases = vocabs['relation_start_basis']['values']
    end_bases = vocabs['relation_end_basis']['values']
    date_bases = vocabs['relationship_date_basis']['values']
    statuses = vocabs['claim_status']['values']
    booleans = vocabs['boolean']['values']

    seen = set()
    ids_order = []
    out_rows = []
    for i, r in enumerate(rows, start=2):
        w = '%s line %d' % (where, i)
        if len(r) != len(h):
            err(w, 'expected %d fields, found %d' % (len(h), len(r)))
            continue
        d = dict(zip(h, r))
        aid = d.get('appointment_id', '')
        if not STAFF_RE.fullmatch(aid):
            err(w, 'appointment_id %r does not match SA0001' % aid)
        if aid in seen:
            err(w, 'duplicate appointment_id %s' % aid)
        seen.add(aid)
        ids_order.append(aid)

        uid, pid = d.get('unit_id', ''), d.get('person_id', '')
        if uid not in units:
            err(w, 'unit_id %r is not a unit of data/units.csv' % uid)
        if pid not in people_by_id:
            err(w, 'person_id %r is not in data/people.csv' % pid)
        if d.get('staff_role') not in staff_roles:
            err(w, 'staff_role %r not in vocabulary staff_role' % d.get('staff_role'))
        for col in ('end_unknown', 'change_undated'):
            if d.get(col) not in booleans:
                err(w, '%s %r is not a boolean (true or false)' % (col, d.get(col)))
        if d.get('valid_from_basis') not in start_bases:
            err(w, 'valid_from_basis %r not in vocabulary relation_start_basis' % d.get('valid_from_basis'))
        if d.get('valid_to_basis') not in end_bases:
            err(w, 'valid_to_basis %r not in vocabulary relation_end_basis' % d.get('valid_to_basis'))
        if d.get('date_basis') not in date_bases:
            err(w, 'date_basis %r not in vocabulary relationship_date_basis' % d.get('date_basis'))
        if d.get('status') not in statuses:
            err(w, 'status %r not in vocabulary claim_status' % d.get('status'))
        cg = (d.get('conflict_group_id') or '').strip()
        if d.get('status') in ('alternate', 'disputed') and not cg:
            err(w, 'status %s requires a conflict_group_id' % d.get('status'))
        if cg and not GROUP_RE.fullmatch(cg):
            err(w, 'conflict_group_id %r is not a conflict group (G001 onward)' % cg)

        vf, vt = _date(d.get('valid_from')), _date(d.get('valid_to'))
        vfl, vte = _date(d.get('valid_from_latest')), _date(d.get('valid_to_earliest'))
        if not d.get('valid_from') or vf is None:
            err(w, 'valid_from %r is blank or not a valid date YYYY-MM-DD' % d.get('valid_from'))
        if d.get('valid_to') and vt is None:
            err(w, 'valid_to %r is not a valid date YYYY-MM-DD' % d.get('valid_to'))
        if d.get('valid_from_latest') and vfl is None:
            err(w, 'valid_from_latest %r is not a valid date YYYY-MM-DD' % d.get('valid_from_latest'))
        if d.get('valid_to_earliest') and vte is None:
            err(w, 'valid_to_earliest %r is not a valid date YYYY-MM-DD' % d.get('valid_to_earliest'))
        if vf and vt and vt < vf:
            err(w, 'valid_to %s is before valid_from %s' % (d.get('valid_to'), d.get('valid_from')))
        if vf and vfl and vfl < vf:
            err(w, 'valid_from_latest %s is before valid_from %s' % (d.get('valid_from_latest'), d.get('valid_from')))
        if vt and vte and vte > vt:
            err(w, 'valid_to_earliest %s is after valid_to %s' % (d.get('valid_to_earliest'), d.get('valid_to')))
        if vte and not d.get('valid_to'):
            err(w, 'valid_to_earliest needs valid_to (the latest possible end)')
        if bool(d.get('valid_to')) != (d.get('valid_to_basis') != 'open_at_last_claim'):
            err(w, 'valid_to %r and valid_to_basis %s disagree (blank valid_to <=> open_at_last_claim)' % (
                d.get('valid_to'), d.get('valid_to_basis')))
        if d.get('valid_to_basis') == 'inferred_from_next_claim' and not d.get('valid_to_earliest'):
            err(w, 'inferred_from_next_claim needs valid_to_earliest')
        for tk, dk in (('valid_from_time', 'valid_from'), ('valid_to_time', 'valid_to')):
            if d.get(tk):
                if not d.get(dk):
                    err(w, '%s needs %s' % (tk, dk))
                if not TIME_RE.fullmatch(d.get(tk)):
                    err(w, '%s %r is not HH:MM' % (tk, d.get(tk)))
        _check_refs_and_locator(w, d, ref_ids, br, err)
        out_rows.append(d)

    if ids_order != sorted(ids_order, key=lambda x: int(x[2:]) if STAFF_RE.fullmatch(x) else x):
        err(where, 'rows must be sorted by appointment_id')
    nums = [n for n in (_id_num(x, 'SA') for x in ids_order) if n is not None]
    if nums:
        gaps = sorted(set(range(1, max(nums) + 1)) - set(nums))
        if gaps:
            err(where, 'appointment_id(s) below the highest are unused (ids are assigned without gaps): %s' %
                (', '.join('SA%04d' % g for g in gaps[:20]) + (' ...' if len(gaps) > 20 else '')))

    # Exclusive staff posts: preferred rows for the same (unit_id, staff_role) must not overlap.
    by_unit_role = defaultdict(list)
    for d in out_rows:
        if d.get('status') == 'preferred' and d.get('staff_role') in EXCLUSIVE_STAFF_ROLES:
            by_unit_role[(d.get('unit_id'), d.get('staff_role'))].append(d)

    def interval(d):
        a = _date(d.get('valid_from'))
        b = _date(d.get('valid_to')) if d.get('valid_to') else datetime.date(9999, 12, 31)
        return a, b

    for key, rs in by_unit_role.items():
        for i, a in enumerate(rs):
            a0, a1 = interval(a)
            if not a0:
                continue
            for b in rs[i + 1:]:
                b0, b1 = interval(b)
                if not b0:
                    continue
                start, end = max(a0, b0), min(a1, b1)
                if start > end or start == end:
                    continue
                ag = (a.get('conflict_group_id') or '').strip()
                bg = (b.get('conflict_group_id') or '').strip()
                if ag and ag == bg:
                    continue
                err(where, 'preferred exclusive staff appointments %s and %s overlap on %s (%s %s to %s)' % (
                    a['appointment_id'], b['appointment_id'], key[0], key[1], start, end))
    return out_rows


def _check_person_activities(units, people_by_id, places_by_id, events_by_id, losses_by_id, vocabs, ref_ids, validate, br):
    err = validate.err
    where = 'data/person_activities.csv'
    p = path('person_activities')
    sch = common.load_schema('person_activities')
    fields = sch['fields']
    h_expected = [f['name'] for f in fields]
    if not os.path.isfile(p):
        err(where, 'missing (schema/person_activities.schema.json)')
        return []
    h, rows = common.read_rows(p)
    if h != h_expected:
        err(where, 'header %s != schema/person_activities.schema.json %s' % (h, h_expected))
        return []

    act_types = vocabs['person_activity_type']['values']
    precisions = vocabs['date_precision']['values']
    confidences = vocabs['identity_confidence']['values']
    statuses = vocabs['claim_status']['values']
    perspectives = vocabs['source_perspective']['values']

    seen = set()
    ids_order = []
    out_rows = []
    for i, r in enumerate(rows, start=2):
        w = '%s line %d' % (where, i)
        if len(r) != len(h):
            err(w, 'expected %d fields, found %d' % (len(h), len(r)))
            continue
        d = dict(zip(h, r))
        aid = d.get('activity_id', '')
        if not ACTIVITY_RE.fullmatch(aid):
            err(w, 'activity_id %r does not match PA0001' % aid)
        if aid in seen:
            err(w, 'duplicate activity_id %s' % aid)
        seen.add(aid)
        ids_order.append(aid)

        if d.get('person_id') not in people_by_id:
            err(w, 'person_id %r is not in data/people.csv' % d.get('person_id'))
        if d.get('activity_type') not in act_types:
            err(w, 'activity_type %r not in vocabulary person_activity_type' % d.get('activity_type'))
        dt = _date(d.get('date'))
        dtl = _date(d.get('date_latest'))
        if not d.get('date') or dt is None:
            err(w, 'date %r is blank or not a valid date YYYY-MM-DD' % d.get('date'))
        if d.get('date_latest') and dtl is None:
            err(w, 'date_latest %r is not a valid date YYYY-MM-DD' % d.get('date_latest'))
        if dt and dtl and dtl < dt:
            err(w, 'date_latest %s is before date %s' % (d.get('date_latest'), d.get('date')))
        if d.get('date_precision') not in precisions:
            err(w, 'date_precision %r not in vocabulary date_precision' % d.get('date_precision'))
        if d.get('time') and not TIME_RE.fullmatch(d.get('time')):
            err(w, 'time %r is not HH:MM' % d.get('time'))
        if d.get('unit_id') and d['unit_id'] not in units:
            err(w, 'unit_id %r is not a unit of data/units.csv' % d['unit_id'])
        if d.get('place_id') and d['place_id'] not in places_by_id:
            err(w, 'place_id %r is not a place of data/places.csv' % d['place_id'])
        if d.get('event_id') and d['event_id'] not in events_by_id:
            err(w, 'event_id %r is not an event of data/events.csv' % d['event_id'])
        if d.get('loss_id') and d['loss_id'] not in losses_by_id:
            err(w, 'loss_id %r is not a loss of data/losses_and_captures.csv' % d['loss_id'])
        if not (d.get('description') or '').strip():
            err(w, 'description is blank')
        if d.get('identity_confidence') not in confidences:
            err(w, 'identity_confidence %r not in vocabulary identity_confidence' % d.get('identity_confidence'))
        if d.get('status') not in statuses:
            err(w, 'status %r not in vocabulary claim_status' % d.get('status'))
        cg = (d.get('conflict_group_id') or '').strip()
        if d.get('status') in ('alternate', 'disputed') and not cg:
            err(w, 'status %s requires a conflict_group_id' % d.get('status'))
        if cg and not GROUP_RE.fullmatch(cg):
            err(w, 'conflict_group_id %r is not a conflict group (G001 onward)' % cg)
        sp = (d.get('source_perspective') or '').strip()
        if sp and sp not in perspectives:
            err(w, 'source_perspective %r not in vocabulary source_perspective' % sp)
        _check_refs_and_locator(w, d, ref_ids, br, err)
        out_rows.append(d)

    if ids_order != sorted(ids_order, key=lambda x: int(x[2:]) if ACTIVITY_RE.fullmatch(x) else x):
        err(where, 'rows must be sorted by activity_id')
    nums = [n for n in (_id_num(x, 'PA') for x in ids_order) if n is not None]
    if nums:
        gaps = sorted(set(range(1, max(nums) + 1)) - set(nums))
        if gaps:
            err(where, 'activity_id(s) below the highest are unused (ids are assigned without gaps): %s' %
                (', '.join('PA%04d' % g for g in gaps[:20]) + (' ...' if len(gaps) > 20 else '')))
    return out_rows


def _check_person_identity_links(people_by_id, vocabs, ref_ids, validate, br):
    err = validate.err
    where = 'data/person_identity_links.csv'
    p = path('person_identity_links')
    sch = common.load_schema('person_identity_links')
    fields = sch['fields']
    h_expected = [f['name'] for f in fields]
    if not os.path.isfile(p):
        err(where, 'missing (schema/person_identity_links.schema.json)')
        return []
    h, rows = common.read_rows(p)
    if h != h_expected:
        err(where, 'header %s != schema/person_identity_links.schema.json %s' % (h, h_expected))
        return []

    relations = vocabs['person_identity_relation']['values']
    seen_pairs = set()
    order_keys = []
    out_rows = []
    for i, r in enumerate(rows, start=2):
        w = '%s line %d' % (where, i)
        if len(r) != len(h):
            err(w, 'expected %d fields, found %d' % (len(h), len(r)))
            continue
        d = dict(zip(h, r))
        pa, pb = d.get('person_id_a', ''), d.get('person_id_b', '')
        if not PERSON_RE.fullmatch(pa):
            err(w, 'person_id_a %r does not match PE0001' % pa)
        elif pa not in people_by_id:
            err(w, 'person_id_a %r is not in data/people.csv' % pa)
        if not PERSON_RE.fullmatch(pb):
            err(w, 'person_id_b %r does not match PE0001' % pb)
        elif pb not in people_by_id:
            err(w, 'person_id_b %r is not in data/people.csv' % pb)
        if pa and pb and pa == pb:
            err(w, 'person_id_a and person_id_b must be two different people (%s)' % pa)
        na, nb = _id_num(pa, 'PE'), _id_num(pb, 'PE')
        if na is not None and nb is not None and na > nb:
            err(w, 'person_id_a (%s) must be lower than person_id_b (%s)' % (pa, pb))
        pair = tuple(sorted((pa, pb)))
        if pair in seen_pairs:
            err(w, 'duplicate identity link for (%s, %s)' % (pa, pb))
        seen_pairs.add(pair)
        order_keys.append((na if na is not None else -1, nb if nb is not None else -1))
        if d.get('relation') not in relations:
            err(w, 'relation %r not in vocabulary person_identity_relation' % d.get('relation'))
        _check_refs_and_locator(w, d, ref_ids, br, err)
        out_rows.append(d)

    if order_keys != sorted(order_keys):
        err(where, 'rows must be sorted by person_id_a then person_id_b')
    return out_rows


def check_all(units, people_by_id, places_by_id, events_by_id, losses_by_id, vocabs, validate):
    """Validate staff_appointments, person_activities and person_identity_links. Returns {name: rows}."""
    import build_references as br
    ref_ids = {m['reference_id'] for m in br.read_meta()[1]} if os.path.isfile(br.META_CSV) else set()
    return {
        'staff_appointments': _check_staff_appointments(units, people_by_id, vocabs, ref_ids, validate, br),
        'person_activities': _check_person_activities(
            units, people_by_id, places_by_id, events_by_id, losses_by_id, vocabs, ref_ids, validate, br),
        'person_identity_links': _check_person_identity_links(people_by_id, vocabs, ref_ids, validate, br),
    }


def cited_references():
    """Reference ids cited by any row of the three people side tables."""
    import build_references as br
    ids = set()
    for name in TABLES:
        p = path(name)
        if os.path.isfile(p):
            for r in common.read_dicts(p)[1]:
                ids |= set(br.parse_ids(r.get('reference_ids', '')))
    return ids


def used_people():
    """Person ids referenced by staff_appointments, person_activities or person_identity_links."""
    ids = set()
    for name, cols in (
        ('staff_appointments', ('person_id',)),
        ('person_activities', ('person_id',)),
        ('person_identity_links', ('person_id_a', 'person_id_b')),
    ):
        p = path(name)
        if os.path.isfile(p):
            for r in common.read_dicts(p)[1]:
                for c in cols:
                    v = (r.get(c) or '').strip()
                    if v:
                        ids.add(v)
    return ids
