# Recommendations for data structures and analysis

Originally prepared November 1, 2026. Updated December 5, 2026 to reflect the current atlas and WWII exports. The priorities below describe the original proposals. Each section identifies the foundation available for further work.

The existing claim-based model is a good foundation. Stable IDs, separate unit/place/operation entities, preserved conflicts, dated command relations, role-based citations, controlled vocabularies and existing validators should be retained. Most near-term improvements can be generated exports or reports rather than changes to master records.

## Priority overview

| Priority | Recommendation | Expected benefit |
| --- | --- | --- |
| High | 1. Publish a complete, versioned web data package | A reproducible, self-contained app input |
| High | 2. Define typed exports and field semantics | Consistent parsing and fewer interpretation errors |
| High | 3. Reuse temporal logic with shared examples | Command/activity answers agree across tools and UI |
| High | 4. Generate coverage and evidence-quality reports | Makes gaps visible and guides research |
| Medium | 5. Create a focused source-review queue | Improves the most consequential uncertain records first |
| Medium | 6. Expand automated cross-export checks | Prevents a valid dataset from producing incomplete app data |
| Medium | 7. Record conflict subjects explicitly | Explains what sources actually disagree about |
| Medium | 8. Represent uncertain event dates explicitly | Supports honest date filtering and timelines |
| Later | 9. Add sourced unit names and lineage links | Better search and continuity across reorganizations |
| Later | 10. Add selected gazetteer identifiers or geometry | Better place matching and carefully sourced spatial detail |

## 1. Publish a complete, versioned web data package

**Current status:** `scripts/prepare-data.mjs` already builds one deterministic atlas package from seven inputs, with record counts, observed date bounds, citation, license and input hashes. The upstream build provides full unit CSV and JSON exports. The atlas still reads the master table for unit metadata and joins the generated coverage summary.

**Remaining work for publication:** Extend the existing manifest as needed to document:

- Data schema/export version and source revision identifier.
- Files, row counts and content hashes.
- Observed minimum and maximum claim dates, separately from the intended historical scope.
- Coordinate system, date conventions, dataset citation and attribution information.
- Which exports are subsets, and which fields or relationship classes they omit.

Keep reproducible data files deterministic. If a deployment timestamp is useful, store it as release metadata rather than making every build differ. If embedding a Git revision, define it as the input/source revision so generating and committing the exports does not create a self-referencing revision problem.

**Success criterion:** A published package identifies its inputs, distinguishes the surveyed scope from the observed claim date bounds, and documents the semantics and omissions that downstream consumers need.

## 2. Define typed exports and field semantics

**Current status:** The preparation script converts the selected booleans, numbers, ID lists and JSON fields, and the frontend defines its consumption types in `src/types.ts`. The atlas derives map features from the packaged claims. Blank and `unknown` still have field-specific meanings. Blank composition can mean unchanged from the previous record.

**Recommendation:** Document the typed package and its missing-value semantics per field, particularly composition, activity, opponents, strength and location provenance. Preserve original values and provenance when deriving an interpreted value.

Specify a field contract for both full and map exports. Either join map features to full claims by `claim_id`, or generate map features from the typed full records. Include structured activity in any map export that supports activity filtering. Keep date-only values as calendar dates and define stable ordering for events on the same day.

**Success criterion:** One parsing policy produces consistent values in maps, tables, filters and downloads. No component treats `"false"` as true, missing strength as zero, blank activity as idle, or blank composition as an empty formation.

## 3. Reuse temporal logic with shared examples

**Observed:** `scripts/who_controls.py` and `scripts/activity.py` already implement meaningful temporal rules, and `scripts/semantic_tests.py` already tests many command and activity scenarios. Reimplementing them independently in the browser would create a second interpretation of the dataset.

**Recommendation:** Agree on a reusable result contract for temporal queries: value, certain/possible/unknown result, support, relevant interval, evidence claim IDs and explanation. Retain the scripts' existing meaning of certainty; it describes support under the query rules, not historical infallibility. Extract shared query functions where useful, or port them with machine-readable examples whose expected answers come from reviewed cases.

Cover inclusive boundaries, same-day handovers with and without times, uncertain starts/ends, overlapping command holders, organic versus operational parents, stale open command intervals, activity point precedence, inferred closures and the 30-day horizon for otherwise open activity spans. That activity horizon must not become a location carry-forward rule.

**Success criterion:** The same unit/date/time produces the same answer and explanation in the Python tools and UI. Unknown location between observations remains unknown.

## 4. Generate coverage and evidence-quality reports

**Current status:** The build publishes `coverage.csv`, `coverage_by_unit.csv` and `coverage_by_month.csv`. The atlas uses claim counts and date bounds from `coverage.csv` in the formation catalogue and detail panel. See [Data notes](DATA_NOTES.md) for the current inventory.

**Recommendation:** Reuse those exports for an evidence-quality summary and generate any missing measures needed for:

- Claims and distinct observed dates by unit, nationality, echelon, month and operation.
- First/last observations and gaps between dated observations, explicitly labeled as observation gaps rather than absence or stationary periods.
- Location basis, precision band, temporal offset and point meaning distributions.
- Activity annotation coverage, distinguishing points, closed spans and open spans; blank does not mean a reviewed negative finding.
- Citation locator coverage, independent source-family counts, source-role coverage, and source link-check age/status.
- Conflict counts by group and subject, with counts of preferred versus all claims shown separately.

Use denominators appropriate to the question: distinct units or dates for coverage, conflict groups for disputed events, source families for corroboration. Report both numerators and denominators. Coordinate services should not count as independent corroboration of a historical event. A locator is useful evidence access, not proof that a claim is correct.

**Success criterion:** The report identifies where additional research will improve the dataset. Map density and event counts are described as documentation density, not force density, operational intensity or strength. No completeness percentage is reported without a defined expected population and time window.

## 5. Create a focused source-review queue

**Current status:** The repository has coordinate and temporal audits and publishes `build/review_queue.csv`. Some location support and uncertainty remain in narrative notes.

**Recommendation:** Use the existing queue as the starting point for reviewing blank location bases, large location-date offsets, uncertain command transitions and consequential conflicts. Where the review needs additional fields, record the claim or relation ID, reason, evidence links, priority, outcome and resolution revision. Add source locators and refine citation roles where the evidence supports doing so.

Prioritize consequence and uncertainty together. Confidence 0.3 is not by itself a defect: a representative point may correctly receive that score. Preserve unresolved records and their caveats instead of assigning precision or support merely to complete a field.

**Success criterion:** Each reviewed item has a documented confirmed/corrected/unresolved outcome. Research adds traceable evidence and clearer limits rather than mechanically increasing confidence.

## 6. Expand automated cross-export checks

**Observed:** CI already validates the master data, builds exports, checks committed output freshness and runs extensive semantic scenarios. Coordinate and temporal audits are intentionally non-failing review prompts. Extend this system rather than duplicating it.

**Recommendation:** Build on the atlas preparation script's ID, coordinate and join checks. Add automated checks for the generated package's field types, counts, required UI fields, and preservation of provenance and uncertainty. Where consumers use both full and map exports, check claim IDs and coordinates across them. The current frontend tests exercise map bounds using fixtures.

Give audit findings stable codes and a machine-readable output, alongside the human report. Separate accepted/documented findings from newly introduced ones. Promote only unambiguous invariants to blocking failures; leave historically plausible anomalies as source-review prompts.

**Success criterion:** A missing lookup, dropped activity field or export mismatch fails publication. A legitimate uncertain historical relationship is preserved and explained rather than rejected merely for being uncertain.

## 7. Record conflict subjects explicitly

**Observed:** `conflict_group_id` and `claim_status` preserve competing claims, but the columns do not say whether a group concerns date, location, commander, event interpretation or another subject. Notes contain context, and the existing audit already looks for sequences mistakenly grouped as conflicts.

**Recommendation:** If conflict explanations are part of the UI, add a small conflict-group table with ID, one or more disputed fields, summary, review status, and a sourced rationale for the current preference or lack of preference. Keep member claims and their original evidence. Retain the existing per-claim status unless a reviewed migration deliberately changes it.

**Success criterion:** A user can distinguish an agreed event with a disputed date from a disputed location or event. Settled groups retain a documented history without silently losing alternative evidence.

## 8. Represent uncertain event dates explicitly

**Observed:** Claim `date` is required as a single day. Documentation describes month-level and approximate dates, whose limitations may be expressed in notes and confidence. Command relations already have date ranges and boundary bases, but claims do not have equivalent event-date fields.

**Recommendation:** First audit actual use of approximate event dates. If filtering/timeline behavior requires it, introduce optional earliest/latest event dates and a controlled date precision/basis. Preserve the existing date as an explicitly documented sorting/display anchor during migration. Keep event-date uncertainty separate from `location_date` and `location_basis`, which concern the coordinate's provenance.

Define filtering semantics before migration: an exact-date observation differs from an event whose possible range intersects that date. Backfill only where reviewed evidence supports a range; do not infer a full-month range from a note without checking its meaning. New columns such as these or separate event-support fields require Scott's approval before implementation.

**Success criterion:** A month-level event can appear as approximate without being counted or presented as an exact occurrence on the first day of the month.

## 9. Add sourced unit names and lineage links when needed

**Current status:** Place aliases already exist. The dataset records unit lineage in `data/unit_lineage.csv`, publishes predecessor and successor IDs in the generated units export, and provides dated commander tables. The atlas search currently uses unit name, ID and nationality.

**Recommendation:** Use the existing lineage IDs if the atlas adds navigation between formations. If search requires historical or translated names, add sourced aliases with optional date validity and language.

**Success criterion:** Searching a historical or translated name finds the intended unit. Lineage links lead to the related formations' distinct records.

## 10. Add selected gazetteer identifiers or geometry when justified

**Observed:** Places have names, aliases, point/area/line kinds and coordinate provenance, but both GeoJSON exports contain only Point geometries. Gazetteer IDs are already mentioned as a future improvement in the roadmap.

**Recommendation:** Add verified external place identifiers selectively, recording provenance and historical naming context. Add sourced lines/polygons only for a concrete use case and with their date, meaning and precision documented. Keep representative points available for current consumers. A precision-radius circle is a visualization of an estimate, not a historical sector boundary or confidence contour.

**Success criterion:** External IDs improve matching without merging different historical places. Any nonpoint geometry is traceable to a source and appropriate period; modern administrative boundaries are not silently substituted for wartime unit areas.

## Suggested implementation order and limits

Build on the existing package and coverage exports. Document and test the package contract before extending it for new layers or queries. Use the Python temporal rules and reviewed examples if the atlas adds date-specific command or activity views.

Measure browser download size, parse time and responsiveness with the expanded atlas before choosing whether to split the package or change how the app renders observations.

## Repository references

- [Development notes and historical verification](DEVELOPMENT_NOTES.md)
- [Data review notes](DATA_NOTES.md)
- [Schema reference](../WorldWar2/schema/README.md) and [vocabularies](../WorldWar2/schema/vocabularies.json)
- [Build implementation](../WorldWar2/scripts/build.py)
- [Command query rules](../WorldWar2/scripts/who_controls.py) and [activity query rules](../WorldWar2/scripts/activity.py)
- [Semantic scenarios](../WorldWar2/scripts/semantic_tests.py)
- [Temporal audit](../WorldWar2/scripts/audit_temporal_relationships.py) and [command/location audit](../WorldWar2/scripts/audit_command_location.py)
- [CI validation workflow](../.github/workflows/validate.yml)
- [Methodology](../WorldWar2/docs/methodology.md), [roadmap](../WorldWar2/docs/roadmap.md) and [reuse guidance](../WorldWar2/docs/reuse_and_attribution.md)
