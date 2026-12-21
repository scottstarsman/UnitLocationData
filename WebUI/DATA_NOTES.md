# Data review for the Web UI

Updated December 5, 2026 against the checked-in WWII exports and WebUI source. The initial implementation record lives in [Development notes](DEVELOPMENT_NOTES.md).

## Repository map

- `../WorldWar2/build/`: generated, committed consumption files; use these as the app's primary inputs. Never hand-edit them.
- `../WorldWar2/data/`: master CSVs, including one claim file per unit under `claims/<nationality>/`, unit identities, source metadata, places, operations, and command evidence.
- `../WorldWar2/schema/`: JSON schemas, foreign keys, vocabulary descriptions and display ordering. `vocabularies.json` is the vocabulary authority.
- `../WorldWar2/scripts/`: Python standard-library build, validation, temporal queries, audits and migrations.
- `../WorldWar2/docs/`: methodology, source and attribution guidance, coverage, review history and [maintainer notes](../WorldWar2/docs/maintainers.md). Historical narrative counts can lag the actual files.
- `../WorldWar2/archive/`: older flat exports; not an app input.

## Current build inventory

The [upstream build manifest](../WorldWar2/build/manifest.json) reports schema `1.1.0` and data version `1.1.0-rc1`. The inventory includes both atlas inputs and related exports.

| File | Rows/features | Purpose |
| --- | ---: | --- |
| `all_claims.csv` | 14,877 | Atlas input. Full claim records, 65 columns and about 32 MB before packaging |
| `coverage.csv` | 3,325 | Atlas input. Claim counts and first/last claim dates by unit |
| `operations.csv` | 97 | Atlas input. Operation hierarchy, dates, scope and direct/descendant counts |
| `claim_references.csv` | 33,955 | Atlas input. Claim-to-source links by role and locator |
| `units.csv` | 3,325 | Generated unit export. The atlas currently reads `data/units.csv` |
| `claims.geojson` | 14,877 | Claim points with selected properties |
| `places.csv` / `places.geojson` | 5,489 each | Canonical places and their representative points |
| `command_relations.csv` | 3,541 | Preferred non-organic command intervals with evidence and uncertainty |
| `unit_references.csv` | 2,071 | Unit-to-source links by field |
| `operation_references.csv` | 133 | Operation-to-source links |

Claims cover 3,199 distinct units from 1939-08-01 through 1945-05-31. The catalogue has 116 records with `record_status=placeholder`. The UI's placeholder checkbox controls all catalogue entries with zero claim rows. There are 14,517 preferred, 344 alternate and 16 disputed claims.

The domain counts are 11,178 ground, 2,505 air and 1,194 naval. The theater counts are 13,426 Western Europe, 759 Eastern Front, 664 Pacific, 21 home Germany, 5 Mediterranean and 2 Scandinavia. The atlas also reads `data/references.csv` and `data/nationalities.csv`. The complete input list and packaging behavior are in the [WebUI README](README.md).

## Entities and joins

- `claim_id` is the stable claim identity. Use it for detail selection, links and joining GeoJSON to full CSV records. `(unit_id, date, event_type)` is a validation guard with documented exceptions, not the primary key.
- `unit_id` connects claims, coverage, command subjects/higher units, unit references, composition and opponents. The atlas joins coverage counts and date bounds to master records in `data/units.csv`. The upstream build also publishes `units.csv` and `units.json`.
- `place_id` connects claims to places. `location_name` is already derived from the canonical name and the claim's qualifier. Use claim coordinates when mapping claims: an override can differ from the place point.
- `operation_id` connects claims to their most specific operation. Follow `parent_operation_id` in the operations table for ancestors. Claims also carry ready-made labels: `operation`, `operation_type`, `campaign`, `operation_name`, `sub_operation_name`, `operation_path`. Hierarchy filters should include descendants when intended. Operation counts distinguish direct claims from claims including children.
- `conflict_group_id` groups competing claims; blank means no known conflict. A group can have no preferred member when all its members are disputed.
- `relation_id` identifies a command interval. `subject_unit_id` and `higher_unit_id` connect its units; `source_claim_ids` connects evidence claims.
- `reference_id` connects the build reference-link files to `data/references.csv`. The atlas packages that reference metadata and the claim reference links for its source cards.
- `data/nationalities.csv` supplies nationality adjectives and alliance; this lookup also has no build export. `schema/vocabularies.json` supplies controlled values and rank/display ordering.

The build also provides dated commander tenures, organic relations, missions and unit symbols. The atlas does not load those tables directly. The full claim CSV includes derived `commander_on_date` and `sidc` fields. The UI currently displays the claim's `commander` field and draws its own compact symbols.

## Full claim record

The full CSV carries identity and unit descriptors; dated place and provenance; event/activity text; command parent and JSON relationships; commander; component and opponent IDs plus display names; formation/destruction flags; sourced strength JSON and derived strength status; confidence, citations and notes; location date/basis/offset; activity status/basis/span; and derived operation labels.

CSV ingestion must handle quoted commas, quotes and potential multiline fields. Read columns by name. Explicitly convert numeric values and the literal strings `true`/`false` (JavaScript Boolean('false') is true). Empty cells, `unknown` sentinels and numeric zero have different meanings. Parse `command_relationships` as a JSON array and nonblank `strength_json` as an object. Semicolon lists include unit/reference IDs; narrative fields and source locators require their own conventions, not a universal split rule. `source` URLs are separated by ` | `.

Keep date-only values as calendar dates. Avoid browser timezone conversion shifting a claim onto the previous date. Sort dated events by date, then claim ID as the dataset does; do not assume IDs are chronological.

## GeoJSON limitations

All geometries in both GeoJSON files are Points, in WGS84 `[longitude, latitude]` order. A place whose kind is area or line is still represented by a point; no historical boundaries or route geometry are provided.

`claims.geojson` includes claim identifiers and status, unit descriptors, representative locations, event and operation fields, commander fields, reference IDs and SIDC.

It omits notes, parent and command relationships, detailed strength, opponent and composition data, flags, coordinate source details, operation path and structured activity fields. The atlas derives map features from the packaged full claims, which retain those fields.

## Interpreting claims in the atlas

1. Claims are event-based sourced observations. Missing dates do not establish a stationary unit, inactivity or absence. Connecting points or carrying a location forward would introduce a reconstruction and must be an explicit design choice with visible uncertainty.
2. A point can mean headquarters, main body, sector center, front-line point, objective or approach route. Show `location_represents` and `precision_km`; a precision radius is an estimate, not a boundary or a measured error. Distances between representative points are not necessarily distances between units.
3. Confidence uses five rubric values (0.1, 0.3, 0.5, 0.7, 0.9), scoring support for date and location; 0.1 marks a claim that is likely not correct and is only ever an alternate or disputed row, kept to record what a source says. It is not a probability or event truth score. Filtering out low confidence can hide well-supported events whose locations are approximate.
4. The map includes preferred and disputed claims by default and offers an alternate-claims toggle. The chronology includes all claims for the selected unit, and the detail panel links competing records by conflict group.
5. `parent_unit_id` on a claim is its operational parent on that date. A unit's standing, organic, assigned and temporary links are distinct. The build command table excludes organic and nonpreferred relations, so it is not a complete representation of every relationship in the master data.
6. Command intervals are inclusive, can have uncertain date ranges or times, and can overlap. Blank end dates do not establish indefinite command. Preserve boundary bases, `last_listed_date`, `end_unknown`, `change_undated`, support and evidence. `scripts/who_controls.py` implements possible/certain answers, same-day handover ambiguity, staleness and parent precedence; consult it before implementing a date-specific command tree.
7. Structured activity is distinct from event type, narrative `current_activity` and strength. Blank activity means not reviewed, not idle. `scripts/activity.py` implements start/end/point semantics: points take precedence on their day, an explicit end is inclusive, a different start implicitly closes a span the day before, and an otherwise open span is possible for at most 30 days. Inferred activity answers have confidence capped at 0.3. A location itself is not carried forward by these activity rules.
8. Strength can concern a whole unit, sub-force or sector and can have its own `as_of` date. Preserve scope, basis, source and vehicle count type. `unknown` strength is not zero strength.
9. Placeholder units have an identity but no mapped location claims. Coverage is uneven even for active units; active does not mean complete daily coverage.
10. Keep source links and locators accessible. Role-specific source links distinguish event, date, location, command relationship, strength and general support. Coordinate sourcing is a separate concern from historical event support.

## Attribution and scope

The whole repository (data, documentation, scripts and this viewer) is CC BY-SA 4.0 (root `LICENSE`). Review `WorldWar2/docs/reuse_and_attribution.md` and `CITATION.cff` when implementing public credit and downloads. Carry provenance and interpretation fields with mapped/exported claims; include the repository's specified coordinate attribution where applicable. No historical source websites were researched for this structural review.

The December review checked the inventory against the manifest and claim CSV. The November build and validation results are recorded separately in [Development notes](DEVELOPMENT_NOTES.md).
