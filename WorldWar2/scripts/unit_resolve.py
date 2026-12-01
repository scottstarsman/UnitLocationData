#!/usr/bin/env python3
"""Namesake units and the entry-time unit resolver (roadmap 373; branch unit-namesake-checks, 30 November 2026).

A unit id stands for one formation's life. When two different formations carried the same number, the later-entered
one got a year suffix (GER-INF-016D is the 1944 division, GER-INF-016D39 the 1939-40 one). Such records are
*namesakes*. This module finds them and picks, for a claim date, the one record whose life covers that date, so a
1939 row cannot land on a 1944 record by accident.

Namesake sets (namesake_sets):
  1. same base id: NAT-TYPE-NNN<echelon> plus a two-digit year suffix (GER-ARMY-012A and GER-ARMY-012A39);
  2. same nationality, echelon and unit name once parentheses that hold a digit (a year or hull number) are dropped
     (USS Quincy (CA-39) and USS Quincy (CA-71); French I Corps and French I Corps (1939)). Parentheses without a
     digit stay, so "No. 9 (Horsa)" and "No. 9 (H G)" Glider Servicing Units are not namesakes.
  Two records in one set may still be concurrent (the resolver then reports the ambiguity instead of guessing).

Life of a record (lives), the same rules and tolerances as validate.lifespan_issues:
  start = formed_date (first day of a YYYY-MM or YYYY value) and, for a lineage successor (kind other than
  absorbed_into), the lineage date (mid-month for YYYY-MM) minus 7 days; the later of the two;
  an end row (destruction, destroyed or disestablished, preferred) closes the life 3 days after its date;
  a lineage predecessor link closes it 7 days after the lineage date (end of month for YYYY-MM);
  a preferred activation row after a close starts a new life (second formation).
  Unknown bounds stay open.

resolve(): the namesakes whose lives cover the date. None -> NoFit. One -> that record. Several (usually because a
record has no recorded bounds) -> tie-break on evidence unless strict: each candidate's own non-alternate claim
dates (the claim being checked left out) plus its recorded bounds give an evidenced span; the candidate nearest the
date wins only if every other candidate is at least TIE_BREAK_MIN_GAP_DAYS farther away; otherwise Ambiguous.

CLI (run from WorldWar2/):
  python3 scripts/unit_resolve.py GER-INF-016D 1939-10-18        -> prints the chosen unit id (exit 0)
  python3 scripts/unit_resolve.py GER-INF-016D 1939-10-18 --json -> the full answer
  python3 scripts/unit_resolve.py FR-INF-011D 1940-01-05         -> a base id with no plain record works too
  python3 scripts/unit_resolve.py ... --strict                  -> no evidence tie-break
  python3 scripts/unit_resolve.py --sets                         -> every namesake set with each record's lives
  python3 scripts/unit_resolve.py --audit                        -> every non-alternate claim on a namesake record
                                                                    that resolves elsewhere or not at all
Exit codes: 0 resolved, 2 no record fits, 3 ambiguous, 1 usage error.
"""
import argparse
import calendar
import collections
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

END_GRACE_DAYS = 3        # validate.LIFESPAN_END_GRACE_DAYS
LINEAGE_GRACE_DAYS = 7    # validate.LIFESPAN_LINEAGE_GRACE_DAYS
TIE_BREAK_MIN_GAP_DAYS = 365
EVIDENCE_SLACK_DAYS = 365

BASE_RE = re.compile(r'^([A-Z]+-[A-Z0-9]+-\d{3}[A-Z]{1,3})(\d{2})?$')
PAREN_DIGIT_RE = re.compile(r'\([^()]*\d[^()]*\)')


class ResolveError(Exception):
    exit_code = 1

    def __init__(self, msg, candidates=None):
        super().__init__(msg)
        self.candidates = candidates or []


class NoFit(ResolveError):
    exit_code = 2


class Ambiguous(ResolveError):
    exit_code = 3


# ---------------------------------------------------------------- dates

def _d(s, pad='start'):
    """YYYY, YYYY-MM or YYYY-MM-DD -> date. pad: start (1st / 1 Jan), mid (15th / 1 Jul), end (last day)."""
    s = (s or '').strip()
    if len(s) == 10:
        return datetime.date.fromisoformat(s)
    if len(s) == 7:
        y, m = int(s[:4]), int(s[5:])
        return datetime.date(y, m, {'start': 1, 'mid': 15, 'end': calendar.monthrange(y, m)[1]}[pad])
    if len(s) == 4:
        y = int(s)
        return {'start': datetime.date(y, 1, 1), 'mid': datetime.date(y, 7, 1), 'end': datetime.date(y, 12, 31)}[pad]
    return None


def _iso(d):
    return d.isoformat() if d else None


# ---------------------------------------------------------------- loading

def load_units():
    return {u['unit_id']: u for u in common.read_dicts(common.UNITS_CSV)[1]}


def load_claims():
    rows = []
    for p in common.claim_files():
        rows.extend(common.read_dicts(p)[1])
    return rows


def load_lineage():
    import lineage
    return lineage.load()[1]


class Data:
    """Everything the resolver reads; build once and reuse (validate.py passes its own tables)."""

    def __init__(self, units=None, claims=None, lineage_rows=None):
        self.units = units if units is not None else load_units()
        self.claims = claims if claims is not None else load_claims()
        self.lineage = lineage_rows if lineage_rows is not None else load_lineage()
        self.by_unit = collections.defaultdict(list)
        for c in self.claims:
            self.by_unit[c['unit_id']].append(c)
        for v in self.by_unit.values():
            v.sort(key=lambda c: (c['date'], c['claim_id']))
        self.sets = namesake_sets(self.units)


# ---------------------------------------------------------------- namesakes

def base_id(unit_id):
    """NAT-TYPE-NNN<echelon> without a two-digit year suffix, or None for ids outside that pattern."""
    m = BASE_RE.match(unit_id or '')
    return m.group(1) if m else None


def name_key(unit):
    name = PAREN_DIGIT_RE.sub('', unit.get('unit_name') or '')
    name = re.sub(r'\s+', ' ', name).strip().lower()
    if not name:
        return None
    return (unit.get('nationality', ''), unit.get('echelon', ''), name)


def namesake_sets(units):
    """{unit_id: tuple of every record in its namesake set (itself included)}, only for sets of two or more."""
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    groups = collections.defaultdict(list)
    for uid, u in units.items():
        b = base_id(uid)
        if b:
            groups[('base', b)].append(uid)
        k = name_key(u)
        if k:
            groups[('name',) + k].append(uid)
    for members in groups.values():
        for m in members[1:]:
            union(members[0], m)
    sets = collections.defaultdict(list)
    for uid in units:
        sets[find(uid)].append(uid)
    out = {}
    for members in sets.values():
        if len(members) > 1:
            t = tuple(sorted(members))
            for m in members:
                out[m] = t
    return out


def candidates_for(key, data):
    """Records that a unit id or a base id may mean: the namesake set of an existing id, or every id with that base."""
    if key in data.units:
        return list(data.sets.get(key, (key,)))
    b = base_id(key) or key
    found = sorted(u for u in data.units if base_id(u) == b)
    seen = set(found)
    for u in list(found):
        for m in data.sets.get(u, ()):
            if m not in seen:
                seen.add(m)
                found.append(m)
    return sorted(found)


# ---------------------------------------------------------------- lives

def _is_end_row(c):
    return c['event_type'] == 'destruction' or c.get('destroyed') == 'true' or c.get('disestablished') == 'true'


def lives(unit_id, data):
    """List of dicts {start, end, start_basis, end_basis}; start/end are dates (tolerance included) or None (open)."""
    u = data.units[unit_id]
    start, start_basis = None, None
    if u.get('formed_date'):
        start, start_basis = _d(u['formed_date'], 'start'), 'formed_date %s' % u['formed_date']
    for link in data.lineage:
        if link['successor_unit_id'] != unit_id or link['kind'] == 'absorbed_into':
            continue
        mid = _d(link['effective_date'], 'mid')
        if not mid:
            continue
        s = mid - datetime.timedelta(days=LINEAGE_GRACE_DAYS)
        if start is None or s > start:
            start, start_basis = s, 'lineage %s from %s %s' % (link['lineage_id'], link['predecessor_unit_id'], link['effective_date'])
    pref = [c for c in data.by_unit.get(unit_id, []) if c['claim_status'] == 'preferred']
    events = []
    for c in pref:
        if _is_end_row(c):
            events.append((_d(c['date']), 1, 'end', _d(c['date']) + datetime.timedelta(days=END_GRACE_DAYS),
                           'end row %s %s' % (c['claim_id'], c['date'])))
        elif c['event_type'] == 'activation':
            events.append((_d(c['date']), 0, 'act', _d(c['date']), 'activation %s %s' % (c['claim_id'], c['date'])))
    for link in data.lineage:
        if link['predecessor_unit_id'] != unit_id:
            continue
        sd = _d(link['effective_date'], 'end')
        if sd:
            events.append((sd, 1, 'end', sd + datetime.timedelta(days=LINEAGE_GRACE_DAYS),
                           'lineage %s to %s %s' % (link['lineage_id'], link['successor_unit_id'], link['effective_date'])))
    events.sort(key=lambda e: (e[0], e[1]))
    out = []
    cur = {'start': start, 'start_basis': start_basis, 'end': None, 'end_basis': None}
    is_open, closed_on = True, None
    for when, _o, kind, bound, basis in events:
        if kind == 'end' and is_open:
            cur['end'], cur['end_basis'] = bound, basis
            closed_on = when
            out.append(cur)
            is_open = False
        elif kind == 'act' and not is_open and when > closed_on:
            cur = {'start': bound, 'start_basis': basis, 'end': None, 'end_basis': None}
            is_open = True
    if is_open:
        out.append(cur)
    return out


def covers(life, date):
    return (life['start'] is None or date >= life['start']) and (life['end'] is None or date <= life['end'])


def life_text(life):
    return '%s .. %s' % (_iso(life['start']) or 'open', _iso(life['end']) or 'open')


def evidence_span(unit_id, data, exclude_claim=None):
    """(lo, hi) from the record's own non-alternate claim dates and its recorded bounds, or None if it has neither."""
    pts = [_d(c['date']) for c in data.by_unit.get(unit_id, [])
           if c['claim_status'] != 'alternate' and c['claim_id'] != exclude_claim]
    for life in lives(unit_id, data):
        pts += [b for b in (life['start'], life['end']) if b]
    if not pts:
        return None
    return min(pts), max(pts)


# ---------------------------------------------------------------- resolve

def _side_support(life, span, d):
    """(lower, upper): is each side of the date held by a recorded bound, or not contradicted by the record's dated evidence?
    An open side is contradicted when all the record's dated evidence lies more than EVIDENCE_SLACK_DAYS beyond it (a 1939
    record with no end, asked about December 1944). A record with no dated evidence at all (a new record) is not contradicted."""
    slack = datetime.timedelta(days=EVIDENCE_SLACK_DAYS)
    lower = life['start'] is not None or span is None or span[0] <= d + slack
    upper = life['end'] is not None or span is None or span[1] >= d - slack
    return lower, upper


def resolve(key, date, data=None, strict=False, exclude_claim=None):
    """Return a dict {unit_id, basis, candidates}. key: a unit id or a base id; date: YYYY-MM-DD (or YYYY-MM, read as mid-month)."""
    data = data or Data()
    d = _d(date) if len(date or '') == 10 else _d(date, 'mid')
    if d is None:
        raise ResolveError('bad date %r' % date)
    cands = candidates_for(key, data)
    if not cands:
        raise NoFit('no unit record matches %s' % key)
    info = []
    for u in cands:
        lv = lives(u, data)
        span = evidence_span(u, data, exclude_claim)
        cover = [x for x in lv if covers(x, d)]
        i = {'unit_id': u, 'unit_name': data.units[u]['unit_name'], 'lives': [life_text(x) for x in lv],
             'evidence': None if span is None else '%s .. %s' % (_iso(span[0]), _iso(span[1])),
             'fits': bool(cover), 'supported': False, 'distance_days': None}
        if cover:
            i['supported'] = all(_side_support(cover[0], span, d))
        if span is not None:
            i['distance_days'] = 0 if span[0] <= d <= span[1] else min(abs((d - span[0]).days), abs((d - span[1]).days))
        info.append(i)
    fits = [i for i in info if i['fits']]
    if not fits:
        raise NoFit('no record of %s has a life covering %s' % (', '.join(cands), date), info)
    if len(cands) == 1:
        return {'unit_id': fits[0]['unit_id'], 'basis': 'lifespan (no namesake)', 'candidates': info}
    if strict:
        if len(fits) == 1:
            return {'unit_id': fits[0]['unit_id'], 'basis': 'lifespan', 'candidates': info}
        raise Ambiguous('%d records of %s fit %s (strict): %s' % (len(fits), key, date, ', '.join(i['unit_id'] for i in fits)), info)
    strong = [i for i in fits if i['supported']]
    if not strong:
        raise NoFit('only open-ended records fit %s (%s) and their dated evidence lies more than %d days away; '
                    'record a formed_date, an end row or a lineage row first' % (
                        date, '; '.join('%s evidence %s' % (i['unit_id'], i['evidence'] or 'none') for i in fits), EVIDENCE_SLACK_DAYS), info)
    if len(strong) == 1:
        return {'unit_id': strong[0]['unit_id'], 'basis': 'lifespan' if len(fits) == 1 else 'lifespan_and_evidence', 'candidates': info}
    scored = sorted(strong, key=lambda i: (float('inf') if i['distance_days'] is None else i['distance_days'], i['unit_id']))
    b, s2 = scored[0], scored[1]
    if b['distance_days'] is not None and (s2['distance_days'] is None or s2['distance_days'] - b['distance_days'] >= TIE_BREAK_MIN_GAP_DAYS):
        return {'unit_id': b['unit_id'], 'basis': 'claim_evidence', 'candidates': info}
    raise Ambiguous('%d records of %s fit %s and their dated evidence does not separate them: %s' % (
        len(strong), key, date, '; '.join('%s (evidence %s)' % (i['unit_id'], i['evidence'] or 'none') for i in scored)), info)


def resolve_id(key, date, data=None, strict=False):
    """Convenience for entry scripts: the chosen unit id, or a ResolveError (NoFit / Ambiguous)."""
    return resolve(key, date, data, strict)['unit_id']


# ---------------------------------------------------------------- audit

def audit(data=None):
    """Every non-alternate claim on a namesake record that resolves to another record, or to none / several."""
    data = data or Data()
    out = []
    for uid in sorted(data.sets):
        for c in data.by_unit.get(uid, []):
            if c['claim_status'] == 'alternate':
                continue
            try:
                r = resolve(uid, c['date'], data, exclude_claim=c['claim_id'])
                if r['unit_id'] != uid:
                    out.append((uid, c['claim_id'], c['date'], 'resolves to %s (%s)' % (r['unit_id'], r['basis'])))
            except ResolveError as e:
                out.append((uid, c['claim_id'], c['date'], '%s: %s' % (type(e).__name__, e)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('unit', nargs='?', help='unit id or base id (NAT-TYPE-NNN<echelon>)')
    ap.add_argument('date', nargs='?', help='claim date YYYY-MM-DD')
    ap.add_argument('--strict', action='store_true', help='no evidence tie-break')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--sets', action='store_true', help='list every namesake set')
    ap.add_argument('--audit', action='store_true', help='claims on namesake records that resolve elsewhere')
    a = ap.parse_args(argv)
    data = Data()
    if a.sets:
        seen = set()
        for uid in sorted(data.sets):
            t = data.sets[uid]
            if t in seen:
                continue
            seen.add(t)
            print(' | '.join('%s [%s]' % (m, '; '.join(life_text(x) for x in lives(m, data))) for m in t))
        print('%d namesake sets, %d records' % (len(seen), sum(len(t) for t in seen)))
        return 0
    if a.audit:
        rows = audit(data)
        for r in rows:
            print('%s %s %s: %s' % r)
        print('%d claim(s) on namesake records resolve elsewhere or not at all' % len(rows))
        return 0
    if not a.unit or not a.date:
        ap.print_usage()
        return 1
    try:
        r = resolve(a.unit, a.date, data, a.strict)
    except ResolveError as e:
        if a.json:
            print(json.dumps({'error': type(e).__name__, 'message': str(e), 'candidates': e.candidates}, indent=1))
        else:
            print('%s: %s' % (type(e).__name__, e), file=sys.stderr)
        return e.exit_code
    print(json.dumps(r, indent=1) if a.json else r['unit_id'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
