# Schema reference

The machine-readable definitions live next to this file and are what `scripts/validate.py` enforces:

- [`claims.schema.json`](claims.schema.json): column order, types and constraints of every file under `data/claims/` (Frictionless Table Schema style; `vocabulary` is a custom property pointing at a key in `vocabularies.json`).
- [`units.schema.json`](units.schema.json): the same for `data/units.csv`.
- [`relations.schema.json`](relations.schema.json): primary keys and foreign keys of the side tables that have no column schema of their own (`nationalities`, `operations`, `operation_relations`, `operation_exceptions`, `coordinate_exceptions`, `claim_key_exceptions`, `place_merges`, `references_meta`, `claim_reference_roles`).
- [`places.schema.json`](places.schema.json): columns, primary key and foreign key of `data/places.csv`.
- [`missions.schema.json`](missions.schema.json): columns, primary key and foreign keys of the mission files `data/missions/<nationality>/<unit_id>.csv` (decision J1, 17 November 2026; see "missions columns" below).
- [`people.schema.json`](people.schema.json): columns and primary key of `data/people.csv` (`PE0001`+; commanders table, 23 November 2026).
- [`unit_commanders.schema.json`](unit_commanders.schema.json): dated commander tenures (`UC0001`+), modeled on `command_relations.csv`.
- [`unit_commander_claims.schema.json`](unit_commander_claims.schema.json): links from a tenure to the claims that evidence it.
- [`toe_templates.schema.json`](toe_templates.schema.json): columns and primary key of `data/toe_templates.csv` (`TT0001`+; authorized TO&E tables, Task 3, 24 November 2026).
- [`unit_toe.schema.json`](unit_toe.schema.json): dated, sourced assignments of a unit to a template (`UT0001`+), modeled on `unit_commanders.csv`.
- [`losses_and_captures.schema.json`](losses_and_captures.schema.json): columns, primary key and foreign keys of `data/losses_and_captures.csv` (`LC0001`+; 22 December 2026).
- [`unit_strength.schema.json`](unit_strength.schema.json): columns, primary key and foreign keys of `data/unit_strength.csv` (`STR0001`+; 22 December 2026).
- [`events.schema.json`](events.schema.json): columns, primary key and foreign keys of `data/events.csv` (`EV0001`+; 22 December 2026).
- [`staff_appointments.schema.json`](staff_appointments.schema.json): dated staff posts on a unit headquarters (`SA0001`+; 28 December 2026).
- [`person_activities.schema.json`](person_activities.schema.json): dated wartime acts and postwar writings per person (`PA0001`+; 28 December 2026).
- [`person_identity_links.schema.json`](person_identity_links.schema.json): links between separate `data/people.csv` rows that may or may not be the same person (28 December 2026).
- [`vocabularies.json`](vocabularies.json): controlled vocabularies and the confidence rubric.

All CSV files are UTF-8, LF line endings, comma separated, with a header row, minimal quoting (fields with commas, quotes or newlines are quoted). Missing values are empty strings. Dates are `YYYY-MM-DD`. Booleans are lowercase `true`/`false`. Coordinates are decimal degrees (WGS84). The column order is the same in every claim file; `theater` follows `date`.

When you change a column or vocabulary, edit the JSON files and this page together.

## Versions

Public releases carry two version strings, written to `build/manifest.json` from [`release.json`](release.json):

- **schema_version** (currently 1.1.0): MAJOR for a breaking change (renamed or removed column, tightened or renamed vocabulary, reused or reformatted ids); MINOR for an additive table, column or vocabulary value; PATCH for tighter validation of an existing field, or schema docs only.
- **data_version** (currently 1.1.0-rc1): MAJOR when the schema major bumps or a release is announced as incompatible; MINOR when claims, units or other rows are added or materially corrected without a schema break; PATCH for docs, packaging, or typo-level fixes. A later claims pass that does not change the schema is a minor bump (`1.1.0`), not a patch, when "minor" means "more data."

`CITATION.cff` `version` follows `data_version`. The manifest's `generated_at` is the `date_released` at 00:00:00 UTC (not the wall clock) so `python scripts/build.py --check` is deterministic. It uses `source_tree_sha256` of the tracked non-generated files rather than `git rev-parse HEAD`, because a committed manifest cannot include the hash of the commit that adds it.


## claims columns (`data/claims/<nationality>/<unit_id>.csv`, `build/all_claims.csv`)

| column | type | required | meaning | constraints |
|---|---|---|---|---|
| `claim_id` | string | yes | Unique id of the claim, C0001 onward. One row is one claim ("this unit was here on this date"). Never reused. | pattern `^C\d{4,}$` |
| `conflict_group_id` | string | no | Shared by rows that make competing claims about the same unit and event (G001...). Blank if no known conflict. | pattern `^G\d{3,}$` |
| `claim_status` | string | yes | preferred, alternate or disputed (see vocabulary). | vocabulary `claim_status` |
| `unit_id` | string | yes | Stable unit key, NATION-TYPE-NUMBER+ECHELONLETTER (for example US-INF-029D). Must exist in data/units.csv and match the file name. | pattern `^[A-Z]{2,4}(-[A-Z0-9]+)+$` |
| `date` | date | yes | Date of the claim, YYYY-MM-DD. |  |
| `theater` | string | yes | Theater of this row: the front or rear area where the unit was on the claim date (see vocabulary, [docs/theaters.md](../docs/theaters.md) and "Theater" below). Not repeated from `data/units.csv`: a row may differ from the unit's primary theater. Must equal the `theater` of the row's `operation_id`. | vocabulary `theater` |
| `sub_theater` | string | no | Optional sub-theater of this row (a child of `theater` in `schema/theaters.json`). Existing rows may leave it blank. If both the claim and its operation set `sub_theater`, they must be equal. | vocabulary `sub_theater` |
| `nationality` | string | yes | Nationality of the unit: US, UK, Canada, Germany (extend as needed). Matches the data/claims/<nationality>/ folder in lowercase. | vocabulary `nationality` |
| `unit_name` | string | yes | Unit name only, for example "29th Infantry Division". |  |
| `echelon` | string | yes | Organisational level (see vocabulary). | vocabulary `echelon` |
| `branch` | string | yes | Service or arm (see vocabulary). | vocabulary `branch` |
| `parent_unit_id` | string | no | Unit id (from `data/units.csv`) of the operational parent on that row's date: the formation the unit was attached to or operating under, otherwise its standing parent. It must be the higher unit of one of the relations the claim lists (see [Command relations](#command-relations)). Blank if the unit has no parent (top-level headquarters) or if none was verified; in the second case the claim lists one `unknown` placeholder relation (`higher_unit_id` blank, with a note). The text `unknown` is not a value. The organic parent, when different, is another relation of the claim. | pattern `^[A-Z]{2,4}(-[A-Z0-9]+)+$`; foreign key to `units` |
| `commander` | string | yes | Commander on that date, rank and name as given by sources; "unknown" if not verified. |  |
| `latitude` | number | yes | Decimal degrees WGS84. | -90 to 90 |
| `longitude` | number | yes | Decimal degrees WGS84. | -180 to 180 |
| `place_id` | string | yes | The place the coordinate refers to: a row of data/places.csv (a named settlement or site, an area, sector or beach, or a front or axis). Replaces the free-text location_name, which is rebuilt in build/all_claims.csv from the place name and location_qualifier. | foreign key places.`place_id`; pattern `^PL\d{4,}$` |
| `location_qualifier` | string | no | Optional. What is specific to this claim about the place, as the sources word it: a context note ('division HQ Le Molay-Littry', 'point = Cheux') or the reserved first token `vicinity` (the claim says "vicinity of <place>"; further text follows after '; '). Blank when the claim is simply at the place. Never a place name that is not in places.csv. |  |
| `coord_override` | string | no | Optional. A reason, set only when this claim's latitude/longitude differ from the place's (another geocoder read of the same place, an approximate point). It names the coordinate source of the claim's own point and the distance to the place point ('OpenStreetMap Nominatim (Utah Beach, Manche, France); 290 m from the place point'). Blank when the claim uses the place's point: the validator requires the point to equal the place's exactly when this is blank and to differ when it is set. |  |
| `location_represents` | string | yes | What the point stands for (see vocabulary). | vocabulary `location_represents` |
| `precision_km` | number | yes | Judgment estimate of the radius in km within which the unit probably was (banded). | vocabulary `precision_km` |
| `operation_id` | string | yes | Key of the most specific operation, battle, phase or campaign the row belongs to, in `data/operations.csv` (for example `OP-EPSOM`; `OP-CAMP-NORTHERN-FRANCE` when no named operation applies). The parent chain gives the campaign, the umbrella (Overlord) and the named operation; `build/all_claims.csv` carries them as derived columns. The date should lie inside the operation's dates (naval sortie, approach and withdrawal days outside a battle window go on the parent campaign; see "Operations" below). | pattern `^OP-[A-Z0-9]+(-[A-Z0-9]+)*$` |
| `composing_units` | string | no | Subordinate units that are a unit of `data/units.csv`: `;` list of `unit_id`s (foreign key), listed when first given or when they change. Blank (with `composing_text` blank) means unchanged from the unit's previous row; "unknown" means no data. |  |
| `composing_text` | string | no | Free text for the composition that is not a unit of the table (regiments, battalions, companies, remarks), `;` list (a `;` inside parentheses does not split). `<unit_id> (<qualifier>)` is the qualifier of a unit in `composing_units`. The word "attach" in any form (attached, attachment, ...) is rejected, in the entries and in the qualifiers (use `data/command_relations.csv`, or `docs/deferred_relations.md` for a formation that is not a unit); never the name of a unit that has an id, and no id inside a free-text entry. |  |
| `established` | boolean | yes | True on the row where the source says the unit was formed. | `true`/`false` |
| `disestablished` | boolean | yes | True on the row where the source says the unit was disbanded. | `true`/`false` |
| `destroyed` | boolean | yes | True on the row where the source says the unit was destroyed. | `true`/`false` |
| `confidence` | number | yes | Numeric 0-1 confidence by rubric (see vocabulary). | vocabulary `confidence`; 0 to 1 |
| `source` | string | yes | The readable citation: URLs separated by " \| ". Every row needs at least one URL, and each URL must resolve to an id in `reference_ids`. The coordinate source is not part of it: it is the place's `coord_reference_id` and `coord_source_note` (data/places.csv), or `coord_override` for a claim with its own point. |  |
| `reference_ids` | string | yes | The references that support the row: `;`-separated `reference_id`s from `data/references_meta.csv`, in citation order. The source of truth for the claim-to-reference links; the URLs in `source` must resolve to them. A row at confidence 0.9 should cite two source families (warning). See the References section below. | `R###` ids separated by `;` |
| `source_locator` | string | no | Page, chapter or section per reference: `R398: p. 285, 289; R407: p. 36`. Only ids that are in `reference_ids`; blank when the citation gives no page. | `R###: text` separated by `; ` |
| `event_type` | string | yes | One primary event type (see vocabulary). | vocabulary `event_type` |
| `current_activity` | string | yes | Short phrase saying what the unit is doing on that date at that place; lower-case, free text. |  |
| `engaged_with` | string | no | Enemy units fought on that date: `;` list of `unit_id`s (foreign key). Blank = no combat that day; "unknown" = combat with no opponent identified (the only sentinel). |  |
| `engaged_note` | string | no | Free text for an opponent that cannot be a unit id (an air force, naval forces, an unnamed formation), `;` list. Never the name of a unit that has an id. |  |
| `strength_json` | string | no | Optional JSON object with sourced strength figures: {"basis","as_of","personnel","vehicles","vehicle_count_type","scope","status","source","note"}; scope (whole_unit, sub_force, sector) says what the figure covers and is required whenever personnel is present. `status` (full, reduced or heavily_depleted; vocabulary strength_json_status) is the qualitative strength a source states; a record with a status needs no personnel or vehicles figure. build/all_claims.csv derives `strength_status` from it (destroyed when the destroyed flag is true, unknown when there is no status). See docs/methodology.md. Blank where no source gives figures or a status. |  |
| `notes` | string | yes | Free text: what the source says, caveats, source conflicts, change history. |  |
| `location_date` | date | no | Optional. The date the coordinate is actually documented for, when it differs from `date` (for example the date of the command post list the point was taken from). Blank where the coordinate is for the claim's own date or the date is unknown (older rows not yet reviewed). | valid date |
| `location_basis` | string | no | Optional. How the coordinate relates in time and place to `date` (see vocabulary `location_basis`). Blank on rows not yet reviewed. | vocabulary `location_basis` |
| `activity_status` | string | no | Pilot (October 2026). in_line, reserve, refitting, garrison or transit (vocabulary `activity_status`); blank = not reviewed for activity. | vocabulary `activity_status` |
| `activity_basis` | string | with activity_status | stated or inferred; an inferred activity is read at a confidence of at most 0.3. | vocabulary `activity_basis` |
| `activity_span` | string | with activity_status | start, end or point (vocabulary `activity_span`); see `docs/activity_status_design.md`. | vocabulary `activity_span` |
| `source_perspective` | string | no | Optional (December 2026). Whose side produced the information behind the claim's location: `own_side_record` (a unit's own records or records from its own side) or `opposing_side_intelligence` (intelligence reporting about units on the other side, for example a German intelligence report on an Allied unit or an Allied intelligence report on a German unit). Blank = perspective not recorded; every existing row is blank. | vocabulary `source_perspective` |
| `time_of_day` | string | no | Optional (December 2026). Time of day of the claim's event, 24-hour clock `HH:MM`, when the source gives it. Blank = no time recorded (every row when the column was added). | `HH:MM` |
| `identification_basis` | string | no | Optional (December 2026). How the unit was identified in the source behind the claim: `prisoners`, `captured_documents`, `observation`, `signals_intercept`, `own_records` or `other`. Blank = not recorded (every row when the column was added). | vocabulary `identification_basis` |
| `reported_strength_status` | string | no | Optional (December 2026). The qualitative strength the source itself states for the unit: `full`, `reduced`, `heavily_depleted` or `destroyed`. Requested as `strength_status`; stored under this name because `strength_status` is already the derived column of `build/all_claims.csv` (see Derived values), which is unchanged. Blank = not recorded (every row when the column was added). | vocabulary `reported_strength_status` |

Primary key: `claim_id` (unique across the whole repository). Rows in each file are sorted by `date`, then `claim_id`.

**Claim key.** A unit has at most one claim per `date` and `event_type`: `(unit_id, date, event_type)` is unique across the repository (`uniqueTogether` in `claims.schema.json`; `scripts/validate.py` enforces it). `claim_id` stays the primary key; the key says what the claim is about, so the same event is not entered twice. Two claims may share the key in two cases only:

1. **The sources disagree.** Both claims are in the same conflict group (same `conflict_group_id`, one `preferred` and the others `alternate`, or all `disputed`; see CONTRIBUTING rule 2). Nothing else is needed.
2. **They are different actions of one kind on one day** (for example two attacks by one division at different places, written as one row per action, see "One row, one action" in `docs/methodology.md`). The pair is listed with a reason in `data/claim_key_exceptions.csv`.

### data/claim_key_exceptions.csv (hand-maintained)

| column | description |
|---|---|
| `claim_id` | The claim with the lower id of the pair. |
| `other_claim_id` | The other claim. Together with `claim_id` the primary key; both are foreign keys to claims.`claim_id`. Rows sorted by the pair. |
| `reason` | Why the two are different actions and not duplicates (what differs: the place, the opponent, the objective), with the source if it is not in the claims' notes. |

Validator checks: header, sorted, both ids are claims, the pair really shares `unit_id`, `date` and `event_type` and is not already in one conflict group (an exception that is not needed is an error: remove it), the reason is not blank. A repeated key that is neither in one conflict group nor listed is an error that names both claims. The table is empty today: when the rule was added no claim shared a key (566 claims, 566 distinct keys); the 14 conflict groups differ in date or event type.

### data/retired_claims.csv (hand-maintained)

Claim ids are never reused. A claim that has to leave the data (it was entered by mistake, or it duplicated another claim; a claim that is merely wrong is corrected or contradicted by a conflicting claim, see CONTRIBUTING rule 2 and 6) has its row removed from the claim file and one row added here, so the id stays accounted for. The table is empty today: no id is missing from C0001 to C0566.

| column | description |
|---|---|
| `claim_id` | The retired id (primary key). Never a claim again. Rows sorted by `claim_id`. |
| `replaced_by_claim_id` | The claim that carries on the retired one (foreign key to claims.`claim_id`), or blank when none does. |
| `reason` | Why the claim was removed, and by whom or in which change. |

Validator checks (`scripts/validate.py`): header, sorted, no repeated id, the id is not a claim, the replacement is a claim, the reason is not blank; a gap in the numbering that is not retired is printed as a NOTE (a gap is allowed when the id was never used). `scripts/check_claim_ids.py` compares with an earlier revision (default `origin/main`) and fails when an id of that revision is gone without a row here, belongs to another unit now, or when a retired id was forgotten or reused; it needs git history, so it is run by hand before a pull request.

## missions columns (`data/missions/<nationality>/<unit_id>.csv`, `build/missions.csv`)

Decision J1 of Normandy chunk 5 (Scott, 17 November 2026). One row is **one mission of a flying unit** (not one aircraft or pilot). A mission is **not a location claim**: it says where the unit attacked or flew, not where the unit was, so it never feeds `build/all_claims.csv`, the command relations or the who_controls grid. The unit's position on the day is its **base claim** (`location_represents` `base`). One file per flying unit (`domain` air), like the claim files; `scripts/build.py` concatenates them into `build/missions.csv` (sorted by date then mission id, with `unit_name`, `nationality`, `target_place_name`, `target_latitude`, `target_longitude`, `target_country` and `aircraft_designation` added from the unit, place and aircraft tables; `scripts/missions.py`). Column definitions: `missions.schema.json`.

| column | required | meaning |
|---|---|---|
| `mission_id` | yes | `MSN` and four or more digits (`MSN0001` onward), unique across the files, never reused or renumbered. A removed row goes to `data/retired_missions.csv` (`mission_id,replaced_by_mission_id,reason`). |
| `mission_status` | yes | `preferred`, or `alternate` for a competing reading of the same mission (vocabulary `mission_status`). |
| `conflict_group_id` | for an alternate | `G###` from the **shared G numbering** of the claims: a G id is either a claim group or a mission group, never both. A group has one preferred row and rows of one unit. |
| `unit_id` | yes | The flying unit. When the source names a single squadron as the unit that flew the mission, that squadron's id (Scott, 17 November 2026). When more than one squadron flew, or the source does not name the squadron, the group's id; an unnamed "a squadron" is not guessed. Equals the file name; domain air. A "missions by group" count rolls squadron rows up through the squadron's organic parent relation to the group. |
| `date` | yes | `YYYY-MM-DD`, or `YYYY-MM` when the source gives only the month. |
| `takeoff_time`, `target_time` | no | `HH:MM` when the source states them. |
| `source_mission_number` | no | The unit's own mission number as printed ("158"). |
| `mission_type` | yes | Vocabulary `mission_type`. A combined mission takes the first type stated; the rest go in notes. |
| `target_text` | yes | The target as the source writes it (spelling and question marks kept). |
| `target_category` | no | Vocabulary `mission_target_category`, when the source states the kind of target. |
| `target_place_id` | no | Place of the target or area; **blank when the source names no locatable place** (never guessed). New target places follow the normal place rules and continue the `PL` numbering. |
| `aircraft_type_id` | no | `AT###` (the family row when no variant is given). |
| `aircraft_dispatched`, `aircraft_effective`, `aircraft_lost` | no | Whole numbers, **only the source's own figures** (blank when not given; `0` only when the source says none). `effective` and `lost` are never above `dispatched`. |
| `supported_unit_ids`, `attacked_unit_ids` | no | Units the source names as supported or attacked, `"; "`-separated. Only where a source says so explicitly; never inferred from the area. |
| `operation_id` | no | `OP-...` when a source ties the mission to an operation; a date outside the operation is a warning. |
| `confidence` | yes | The confidence vocabulary read for a mission: 0.9 two independent source families agree; 0.7 one authoritative or primary record (the unit's own official history); 0.5 one secondary source (a unit association compilation); 0.3 the date is approximate. No position cap, except that a target at a `sea_position` place keeps the 0.5 cap. |
| `source`, `reference_ids`, `source_locator` | yes, yes, no | As for claims: URLs separated by ` | `, each the url of a listed reference; at least one reference; locators only for listed references. |
| `notes` | no | Free text with the claim note labels (`Review:`, `Context:` ...). A changed value carries old value, new value and reason. |

Validator checks (`scripts/validate.py`, `check_missions`): header and field values (types, patterns, the three vocabularies, confidence); file path, unit of domain air, nationality folder; unique ids, not retired; rows sorted by date then `mission_id`; a real date not before the theater date floor in `schema/theaters.json`; counts; status and conflict group; supported and attacked units (exist, not the flying unit, not both); the foreign keys of the schema (unit, target place, aircraft type, operation, references); source URLs against `reference_ids`; locators; note labels; the sea-position cap. Warnings: hedge words in notes; an operation that does not cover the date; and, **once per unit**, the missions whose unit (or, for a unit with no claims of its own, its organic parent on the day) has **no base claim in force** that day (the latest non-alternate claim on or before the date is not a base claim, or there is none). `scripts/check_mission_ids.py` (run by `scripts/run_checks.sh`) compares with `origin/main` and fails when a mission id was dropped without a retired row, moved to another unit, or a retired id was forgotten or reused. `data/references.csv` counts the missions that cite each reference (`missions_count`). Semantic test scenario 308 runs these rules on synthetic rows and proves that a mission changes no build output except `build/missions.csv`, `missions_count`, the operation participation/count outputs, and `build/manifest.json`.

## losses and captures (`data/losses_and_captures.csv`, `build/losses_and_captures.csv`)

Added 22 December 2026 (Scott approved the non-geographic additions from the list of possible new tables and columns). One row is one reported figure: prisoners, killed, wounded, missing, or captured or destroyed equipment, with the date, the reporting unit, the subject unit and the place when the source gives them. A loss row is **not a location claim**: it never feeds the claims, the command relations or the who_controls grid. Rows are sorted by `date`, then `loss_id`. `scripts/validate.py` checks the table through `scripts/side_tables.py`. The table was created with its header only.

| column | type | required | meaning |
|---|---|---|---|
| `loss_id` | string | yes | Stable id of the row: LC followed by four or more digits (LC0001), assigned in order and never reused or renumbered. |
| `date` | date | yes | Date the figure is reported for (YYYY-MM-DD). |
| `place_id` | string | no | Place of the loss or capture (data/places.csv), when the source gives one. Blank otherwise. |
| `reporting_unit_id` | string | no | Unit whose report gives the figure (data/units.csv), when it is an identified unit. Blank otherwise; the note can name a reporter that has no unit id. |
| `subject_unit_id` | string | no | Unit that suffered the loss, or whose personnel or equipment was captured, when it is an identified unit (data/units.csv). Blank when the source does not tie the figure to an identified unit. |
| `category` | string | yes | What was lost or captured (vocabulary loss_category). Vocabulary `loss_category`. |
| `count` | integer | no | The number reported, a non-negative integer. Leave blank only when the row records a category without a number; then the note says what the source says. |
| `source_perspective` | string | no | Optional. Whose side produced the information: own_side_record or opposing_side_intelligence (vocabulary source_perspective, as the claim column). Blank = not recorded. Vocabulary `source_perspective`. |
| `reference_ids` | string | yes | The references that support the row: `;`-separated `reference_id`s from `data/references_meta.csv`, in citation order. At least one. |
| `source_locator` | string | no | Page, chapter or section per reference: `R398: p. 285, 289; R407: p. 36`. Only ids that are in `reference_ids`; blank when the citation gives no page. |
| `note` | string | no | Free text: what the source says, the period covered, caveats, and change history (old value, new value, reason). |

## unit strength (`data/unit_strength.csv`, `build/unit_strength.csv`)

Added 22 December 2026 (Scott approved the non-geographic additions). One row is one sourced strength statement for a unit on a date, without needing a location claim on that date. Strength tied to a location claim stays in the claim's `strength_json`. A strength row never feeds the claims, the command relations or the who_controls grid. `scope` is required whenever `personnel` is given; a row needs `personnel` or `equipment_json`. Rows are sorted by `as_of`, then `strength_id`. The table was created with its header only.

| column | type | required | meaning |
|---|---|---|---|
| `strength_id` | string | yes | Stable id of the row: STR followed by four or more digits (STR0001), assigned in order and never reused or renumbered. |
| `unit_id` | string | yes | Unit the figures describe (data/units.csv). |
| `as_of` | date | yes | Date the strength is stated for (YYYY-MM-DD). |
| `personnel` | integer | no | Personnel strength as stated, a non-negative integer. Blank when the source gives no personnel figure. |
| `equipment_json` | string | no | Equipment counts as stated, a JSON object mapping an equipment kind to a non-negative integer, for example {"tanks": 12, "assault guns": 3}; the same shape as strength_json.vehicles. Blank when the source gives no equipment count. |
| `basis` | string | no | What kind of figure it is (vocabulary strength_json_basis: reported_actual, authorized_organization, estimate). Blank when not recorded. Vocabulary `strength_json_basis`. |
| `scope` | string | no | What part of the unit the figures describe (vocabulary strength_json_scope: whole_unit, sub_force, sector). Required whenever personnel is given. Vocabulary `strength_json_scope`. |
| `source_perspective` | string | no | Optional. Whose side produced the information: own_side_record or opposing_side_intelligence (vocabulary source_perspective, as the claim column). Blank = not recorded. Vocabulary `source_perspective`. |
| `reference_ids` | string | yes | The references that support the row: `;`-separated `reference_id`s from `data/references_meta.csv`, in citation order. At least one. |
| `source_locator` | string | no | Page, chapter or section per reference: `R398: p. 285, 289; R407: p. 36`. Only ids that are in `reference_ids`; blank when the citation gives no page. |

## events (`data/events.csv`, `build/events.csv`)

Added 22 December 2026 (Scott approved the non-geographic additions). One row is one dated event that is not a unit location: sabotage, a bridge demolition, an air raid, a resistance action or another such event. An event row never feeds the claims, the command relations or the who_controls grid. Rows are sorted by `date`, then `event_id`. The table was created with its header only.

| column | type | required | meaning |
|---|---|---|---|
| `event_id` | string | yes | Stable id of the row: EV followed by four or more digits (EV0001), assigned in order and never reused or renumbered. |
| `date` | date | yes | Date of the event (YYYY-MM-DD). |
| `time` | string | no | Time of day of the event, 24-hour clock HH:MM, when the source gives it. Blank otherwise. |
| `event_kind` | string | yes | Kind of event (vocabulary event_kind). Vocabulary `event_kind`. |
| `place_id` | string | no | Place of the event (data/places.csv), when the source gives one. Blank otherwise. |
| `actor` | string | no | Who carried out the event, as the source names it (free text; a unit_id is not required). |
| `target` | string | no | What or whom the event was directed at, as the source names it (free text). |
| `result` | string | no | Outcome as the source states it (free text). |
| `reference_ids` | string | yes | The references that support the row: `;`-separated `reference_id`s from `data/references_meta.csv`, in citation order. At least one. |
| `source_locator` | string | no | Page, chapter or section per reference: `R398: p. 285, 289; R407: p. 36`. Only ids that are in `reference_ids`; blank when the citation gives no page. |

## places columns (`data/places.csv`)

One row per place; claims point at it with `place_id`. Primary key `place_id`; rows sorted by `place_id`; `name` unique ignoring case; no alias equals another place's name or its own; foreign key `coord_reference_id` -> references_meta.`reference_id` (a `gazetteer_geocoder` reference, or blank for a hand-worked point). Machine-readable: [`places.schema.json`](places.schema.json). `build/places.csv` adds `claim_count` and `build/places.geojson` maps the places.

| column | type | required | description |
|---|---|---|---|
| `place_id` | string | yes | Stable key PL0001 onward. Never reused. |
| `name` | string | yes | Canonical name, unique (ignoring case) across the table. Settlements are written 'Name, administrative area' as the sources give them. |
| `alt_names` | string | no | Other spellings and names under which claims named the place, separated by '; '. No alias may equal another place's name. |
| `kind` | string | yes | point (a named settlement or site), area (a named area, sector, beach, zone, bridgehead, or named strait or enclosed battleground such as Ironbottom Sound, represented by one point) or line (a front, axis or route, represented by one point on it); `sea_position` (a point at sea that is not a named body of water: a stated or worked coordinate in open ocean, from an anchor place, a distance and a bearing; claims and mission targets at it are capped at confidence 0.5 and `coord_source_note` says how the point was worked). Named waters use `area` and may reach confidence 0.7 when two source families agree; open-ocean pins stay `sea_position`. Approved 26 November 2026 (Guadalcanal air/naval pilot). |
| `latitude` | number | yes | Decimal degrees WGS84 of the place's point. |
| `longitude` | number | yes | Decimal degrees WGS84 of the place's point. |
| `precision_km` | number | yes | The finest radius (banded, vocabulary precision_km) with which any claim has used this point when the place was created; a guide for new claims, not a measured error. A claim keeps its own precision_km. |
| `country` | string | yes | ISO 3166-1 alpha-2 code of the country the point lies in today (vocabulary country). Assigned once from the nearest GeoNames populated place; check border places by hand. `IT` (Italy) was added to the vocabulary on 12 November 2026 (Scott approved), for places on the Italian front and for French and other Allied rows in Italy and Elba. Further modern ISO 3166-1 alpha-2 codes (for example `US`, `JP`, `CN`, `PH`, `IN`, `EG`, and others needed for a first Pacific, CBI, North African or Mediterranean place) were added on 25 November 2026 with the theater vocabulary; add a code in the same pull request when a new place needs one that is not yet in the list. |
| `region` | string | yes | First-level administrative area of the point as GeoNames names it (for example Lower Normandy, Wallonia, Limburg). |
| `coord_reference_id` | string | no | The coordinate service that gave the point: a reference of source_type gazetteer_geocoder in data/references_meta.csv (R001 Wikipedia article coordinates, R002 OpenStreetMap Nominatim). Blank for a point worked out by hand (then coord_source_note says how). |
| `coord_source_note` | string | yes | How the point was obtained, as the claims recorded it: the Wikipedia article ('Wikipedia (en): Brest, France') or the Nominatim query, or for a hand-worked point (blank reference id) the explanation (midpoint of two towns, commune centroid). |

Validator checks: unique ids and names, an alias is not another place's name or alias, sorted, vocabulary for `kind` and `country`, alias rules, `coord_reference_id` is a geocoder and appears in the `reference_ids` of at least one claim at the place, every place has at least one claim (warning), and for every claim the point equals the place's point exactly unless `coord_override` is set (then it must differ and be within 5 km). `check_coordinates.py` also warns for a place or claim point in the open Atlantic and, with `--duplicates`, lists places of kind point within 1 km of each other.

### data/retired_relations.csv (hand-maintained; added 30 November 2026, roadmap 431)

Command-relation ids are never reused, and a relation id keeps its subject, higher unit and relationship (`scripts/check_other_ids.py`). A relation that has to leave `data/command_relations.csv` (for example when a unit record is split into two namesake records and the relation's subject or higher unit moves to the new record) is removed there and one row is added here; the replacement relation takes the next free id, its evidence links in `data/command_relation_claims.csv` move with it, and the full old row is recorded in `docs/changelog.md`.

| column | description |
|---|---|
| `relation_id` | The retired id (primary key). Never a relation again. Rows sorted by `relation_id`. |
| `replaced_by_relation_id` | The relation that carries on the retired one (foreign key to command_relations.`relation_id`), or blank when none does. |
| `reason` | Why the relation was removed, and in which change. |

Validator checks (`scripts/validate.py`, `check_retired_relations`): header, sorted, no repeated id, the id is not a relation, the replacement is a relation, the reason is not blank. `scripts/check_other_ids.py` accepts a relation id of the base revision that is gone only when it has a row here, and fails when a retired id of the base revision was forgotten; `scripts/renumber_new_ids.py` treats retired relation ids as used.

### data/retired_tenures.csv (hand-maintained; added 30 November 2026, roadmap 431)

The same rule for commander tenures (`data/unit_commanders.csv`): a tenure whose unit record is split and which belongs to the new record is removed, re-entered under the next free `UC` id with its claim links in `data/unit_commander_claims.csv`, and recorded here (`tenure_id`, `replaced_by_tenure_id` (foreign key to unit_commanders.`tenure_id`, or blank), `reason`), with its old row in `docs/changelog.md`. Validator checks (`check_retired_tenures`) as for retired relations; `scripts/check_commander_ids.py` accepts a base tenure id that is gone only with a row here; `scripts/renumber_new_ids.py` treats retired tenure ids as used.

### data/place_merges.csv (hand-maintained)

A place id is never reused. When two places turn out to be one, the survivor keeps its id and the other id is retired: its row leaves `data/places.csv`, every claim that pointed at it points at the survivor (the context that made it a separate place moves to the claim's `location_qualifier`, and a name worth finding goes to the survivor's `alt_names`), and one row here says where the id went, so an old reference (a published copy, a note) can be resolved with `places.resolve()`.

| column | description |
|---|---|
| `retired_place_id` | The retired id (primary key). Never a row of `data/places.csv` again; no claim may use it. Rows sorted by this column. |
| `merged_into_place_id` | The survivor: a live row of `data/places.csv` (foreign key `places.place_id`; a retired id is not a survivor). |
| `retired_name` | The name the retired place had. |
| `note` | Why the two are one place and the source for that. |

Validator checks: header, sorted, no repeated or blank value, the retired id is not in `places.csv`, the survivor is, and no claim uses a retired id (the error names the survivor). `build/` does not carry the table; it is part of `data/`.

## Derived values

Not stored in the claim files; rebuilt by `common.load_all_claims()` and carried in `build/all_claims.csv` (the place and value columns have the same names and values as before the places table; the two name columns are new next to the id columns that replaced the old text):

| column | derived from |
|---|---|
| `location_name` | place name and `location_qualifier` (`scripts/places.py`, `display_name`): qualifier token `vicinity` -> `vicinity of NAME`; other qualifier text -> `NAME (text)` |
| `place_name`, `country`, `region`, `coord_reference_id`, `coord_source_note` | the place row (new columns) |
| `location_temporal_offset_days` | `location_date` minus `date` in days; blank when `location_date` is blank |
| `strength_status` | `destroyed` when the `destroyed` flag is true, else `strength_json.status`, else `unknown` |
| `sidc` (last column) | the MIL-STD-2525D / APP-6D 20-digit military symbol code of the unit on the claim date (`scripts/sidc.py`; see "Military symbol codes" below): function from `data/sidc_function_map.csv`, echelon from `data/sidc_echelon_map.csv`, standard identity from the side on the date (Allied viewpoint), status 4 when `destroyed` is true |
| `engaged_with_names` | the display name of each unit in `engaged_with` (`<adjective> <unit_name>`, `common.display_name`), then the entries of `engaged_note` (`scripts/unit_refs.py`) |
| `composing_units_names` | the unit name of each unit in `composing_units` (the display name when the unit's nation differs from the claiming unit's), each followed by its qualifiers from `composing_text`, then the other `composing_text` entries |
| role `location` of a `gazetteer_geocoder` reference | `build_references.derive()`; not stored in `claim_reference_roles.csv` |

The flags `established`, `disestablished` and `destroyed` are kept, because they are not derivable from other columns.

## units columns (`data/units.csv`)

| column | type | required | meaning | constraints |
|---|---|---|---|---|
| `unit_id` | string | yes | Stable unit key. Primary key. | pattern `^[A-Z]{2,4}(-[A-Z0-9]+)+$` |
| `unit_name` | string | yes | Unit name only. |  |
| `nationality` | string | yes | Nationality: the `name` of a row of [`data/nationalities.csv`](#nationalities-columns-datanationalitiescsv) (US, UK, Canada, Germany, Poland, France, Belgium, Netherlands, Czechoslovakia, Allied ...). | foreign key to `nationalities.name` |
| `echelon` | string | yes | Organisational level (see vocabulary). | vocabulary `echelon` |
| `branch` | string | yes | Service or arm (see vocabulary). | vocabulary `branch` |
| `theater` | string | yes | Primary theater(s) of the unit. A single theater code, or pipe-separated codes from the theater vocabulary when the unit served in more than one theater (for example `western_europe\|pacific`). Tokens must be non-empty, unique, and unspaced around the pipe. Claim rows still carry a single theater each, which may differ from the unit's list (since 9 November 2026; multi-value unit field since 27 November 2026). | one or more vocabulary `theater` values, `|`-separated |
| `sub_theater` | string | no | Optional primary sub-theater of the unit (a child of one of its theaters, when the unit lists more than one). Not copied onto claim rows. Existing units may leave it blank. | vocabulary `sub_theater` |
| `parent_unit_id` | string | no | Fixed organic parent unit, used for battle groups and combat commands (their parent division). Blank for units whose parent changes with time, and never used for a temporary or operational assignment (a MAG under a wing on a given date, a ship or Task Group under a Task Force): those go in `data/command_relations.csv`. Use the claim column `parent_unit_id` and the command relations for time-dependent parents. | pattern `^[A-Z]{2,4}(-[A-Z0-9]+)+$`; foreign key to `units` |
| `independent` | boolean | no | `true` when the unit is a separate, independent or ad-hoc formation with no standing organic parent in the dataset (a Marine Raider or Defense battalion, an Army pack-artillery battalion used as corps artillery, a named Japanese detachment, a separate parachute battalion or brigade). Blank or `false` means the unit has, or is expected to have, a standing parent (`organic`, `assigned`, `unspecified_subordination` or `unknown`). When `true`, `scripts/validate.py` does not warn about an attached claim that has no standing-parent entry. | `true`/`false`; blank means false |
| `record_status` | string | yes | `placeholder` (identity only, no claim file; not a claim about location), `partial` (claim file known to be incomplete) or `active` (claim file exists). Exactly the placeholders have no claim file (the validator checks it). The former column `parent_only` said the same and was removed. | vocabulary `record_status` |
| `formed_date` | string | no | Formation or activation date of the unit, or of the designation the record uses (see `unit_note`), as given by `formed_date_source`: `YYYY-MM-DD`, `YYYY-MM` or `YYYY`; blank if unknown. It is not the date the unit arrived in the theater. | pattern `^[0-9]{4}(-[0-9]{2}(-[0-9]{2})?)?$`; must be a real date |
| `formed_date_source` | string | no | URL of the page that gives `formed_date`. Required when `formed_date` is set. | URL |
| `initial_parent_unit_id` | string | no | Placeholder-level hint: the formation the unit is listed under in `initial_parent_source` as of `initial_parent_as_of`. Blank where no source clearly gives it. Not an organic-versus-attached statement and not a claim: time-dependent parents of claim rows go in the claim column `parent_unit_id` and the command relations (`data/command_relations.csv`). Different from `parent_unit_id` (fixed organic parent of battle groups). | pattern `^[A-Z]{2,4}(-[A-Z0-9]+)+$`; foreign key to `units` |
| `initial_parent_as_of` | string | no | Date the listing applies to, `YYYY-MM-DD` or `YYYY-MM` (for example `1944-06-06` for the German 6 June 1944 order of battle). Set together with the two other `initial_parent_*` columns or not at all. | real date |
| `initial_parent_source` | string | no | Source token for the listing. | vocabulary `source_token` |
| `component_of_note` | string | no | Free text on the placeholder parent link, for example why it is blank or that the source lists the unit under two formations. |  |
| `unit_note` | string | no | Free text on the unit's identity: renames, reconstitutions, lineage caveats, uncertain Western Front service. |  |
| `listing_source` | string | no | Semicolon-separated source tokens naming where the unit was found when the placeholder was created. A listing is not evidence of a date or place. | tokens from vocabulary `source_token` |

`domain` (added 4 November 2026, Scott's decision to collect air units and ships where sources give them; required `ground` / `air` / `naval` since the Task 4 fold, 24 November 2026; vocabulary `domain`). Every domain is in the unified `build/` outputs (`all_claims.*`, `claims.geojson`, `units.*`, coverage, place counts, operations, command relations), with a `domain` column on the unit-keyed files. The who_controls grid still defaults to in-scope ground subjects. `scripts/validate.py` checks the value; the claim files of air and naval units follow every claim rule. Flak units (Luftwaffe flak corps, divisions, regiments and battle groups) are domain ground (Scott, 4 November 2026), and so is coastal artillery, whatever service owned it (Kriegsmarine coastal batteries and naval coastal artillery battalions such as `GER-MAA-260`; Scott, 13 November 2026, standing rule 23): `domain` follows the function, and `branch` records the service. `air` is for flying units and air commands, `naval` for ships and naval commands. A place with no claims is acceptable (Scott, 4 November 2026).

`scope` (air-naval schema pass, 13 November 2026; vocabulary `scope`; Task 4 fold, 24 November 2026): `in_scope` (the default) or `out_of_scope`. In `data/units.csv` leave the field blank for an in-scope unit (blank means `in_scope`); do not write the token `in_scope` there — any non-blank source value is treated as a live `out_of_scope` mark (scenario 248). The build fills `in_scope` in `build/units.csv`. A unit marked `out_of_scope`, its claims and its command relations stay in the unified `build/` files with that scope; the who_controls grid still defaults to in-scope ground subjects, whatever the unit's `domain` (standing rule 22); coverage and balance figures for out-of-scope areas are labelled "incidental, not surveyed". `build/units.csv` and `units.json` include `domain`, `scope`, `ship_type`, `hull_number`, `ship_class_id` and the lineage columns.

`ship_type`, `hull_number`, `ship_class_id` (same pass): only on a unit with echelon `naval_unit` (a ship), blank elsewhere. `ship_type` is a US hull code (vocabulary `ship_type`: BB, BC, BM, CV, CVL, CVE, CA, CL, DD, DE, PF, CORV, TB, PG, CM, AM, SS, AGC, APA, AV; national terms stay in the note; the validator warns when a ship has none). `hull_number` is free text as the source gives it (BB-35, L26, 03) and not a key. `ship_class_id` (SC###) links to `data/ship_classes.csv`; the class must exist and its `ship_type` must equal the unit's. The naval echelons (`naval_unit`, `naval_division`, `naval_squadron`, `task_group`, `task_force`, `fleet`) need domain `naval` and have no id letter.

### data/aircraft_types.csv (hand-maintained; `schema/aircraft_types.schema.json`; air schema pass, 13 November 2026)

One row per aircraft type (family) or variant; foreign keys `nationality` -> nationalities.`name` and `parent_type_id` -> aircraft_types.`type_id`. Primary key `type_id` (AT001 onward, never reused); rows sorted by `type_id`; `designation` unique within a nationality. Built like `ship_classes`; build output `build/aircraft_types.csv`.

| column | description |
|---|---|
| `type_id` | AT### |
| `designation` | as the sources name it, variant included (`Fw 190A-8`, `P-47D-40`, `Lancaster I`) |
| `nationality` | the air force that designed or first fielded it; the operator is the unit's nationality (a Canadian-built Lancaster X is `Canada`, its family row is `UK`) |
| `role` | vocabulary `aircraft_role` |
| `manufacturer` | as the source names it, blank if not given |
| `parent_type_id`, `variant` | set together for a variant (one level: family and variant); blank for a family or single-row type |
| `performance_json` | `max_speed`, `range`, `service_ceiling`, `armament`, `bomb_load`, `crew` (vocabulary `aircraft_performance_key`), each `{value, unit, reference_id, note}` with its own source; never estimated; a variant row repeats only the figures that differ from its family row. Schema: `schema/json/performance_json.schema.json` |
| `reference_ids` | the references the row rests on; every `reference_id` in `performance_json` must be listed |
| `type_note` | free text: which variant the figures are for, what the row does not cover |

A unit links to its aircraft through the `aircraft` object of `strength_json` (a dated claim record), not through a unit column: groups converted often, so the type is a dated fact (see the strength_json section and `docs/air_naval_pilot.md` section 9.3).

### data/ship_classes.csv (hand-maintained; `schema/ship_classes.schema.json`; air-naval schema pass, 13 November 2026)

One row per ship class or sub-type; foreign keys `nationality` -> nationalities.`name` and `parent_class_id` -> ship_classes.`class_id`. Primary key `class_id` (SC001 onward, never reused, not the lead ship's id); rows sorted by `class_id`; `class_name` unique within a nationality.

| column | description |
|---|---|
| `class_id` | SC### |
| `class_name` | the class or sub-type as the sources name it (`Fletcher class`, `Hunt class Type II`, `Type VIIC/41`) |
| `nationality` | the navy that designed or operated the class; a ship's flag can differ (a Hunt-class destroyer under the Polish flag keeps the British class) |
| `ship_type` | vocabulary `ship_type`; a sub-type has its parent's type |
| `lead_ship_name` | text, blank when the page gives none |
| `parent_class_id`, `sub_type` | set together for a sub-type (one level: family and sub-type); blank for a family or single-row class |
| `capabilities_json` | as-designed figures, one key per figure (`standard_displacement`, `speed`, `main_armament`, `secondary_armament`, `anti_aircraft`, `torpedo_tubes`, `aircraft`, `complement`; vocabulary `ship_capability_key`), each `{value, unit, reference_id, note}` with its own source; a key is absent when no source gives it; a sub-type row keeps only what differs from its family row (`schema/json/capabilities_json.schema.json`, checked by `scripts/check_json_fields.py`) |
| `reference_ids` | the references the row rests on; every `reference_id` in `capabilities_json` must be listed |
| `class_note` | free text |

A refit is a dated override on a naval claim: `strength_json` with `basis` `refit`, `as_of`, `source` and a `capabilities` object of the changed figures (see the strength_json section). The ship's answer for a date is the latest refit on or before it, else the class row. A reclassification is a `redesignation` claim with "Reclassified from X to Y" in the notes.

**Units below division level** (Scott, 4 November 2026): Units below division level (Scott, 4 November 2026): record regiments, battalions, brigades and companies only when a source traces them up the chain to a parent division or higher (for example H Company, 116th Infantry, 29th Division); leave out small units that cannot be traced (a bare "H Company"). Divisions and above stay the focus. The link to the parent is recorded without breaking the blank-parent rule for claims: a fixed organic parent goes in `units.csv` `parent_unit_id` with an `organic` relation in `data/command_relations.csv`; an attachment (for example an army assault-gun brigade) is an `attached` relation only; the claim column `parent_unit_id` stays blank. The schema already allows `regiment/battle_group` and `battalion` (no echelon letter in the id); companies use echelon `company` (added 4 November 2026 with Scott's approval; rank 0, no echelon letter in the id). **Independent units (Scott, 4 November 2026, 08:53):** independent units of regiment size or larger (regiments, brigades, Kampfgruppen, improvised corps and deputy corps commands) get their own unit entries even with no parent (units.csv `parent_unit_id` blank); units smaller than a regiment still need a traceable parent chain (so heavy Panzer Battalion 506, a battalion with no traced parent, stays out, while Fallschirmjäger-Regiment 9 goes in under the 3rd Fallschirmjäger Division). Old rule: every unit below division level needed a traced parent; new rule: only units below regiment size do. **Irregular forces (Scott, 12 November 2026):** resistance groups, partisan bands and other irregular forces get unit entries only once they are organised into formal military units with a command chain (for example the Dutch Stoottroepen); loose cells and networks (for example the Dutch KP, OD and RVV) are not entered as units. Record their existence, dates and strength in the private notes. The small-unit rule above still applies to the formal units. See [CONTRIBUTING.md](../CONTRIBUTING.md) and [methodology](../docs/methodology.md). **Units of any size (Scott, 19 November 2026):** units of any size (companies, batteries, Staffeln, platoon-level units) are entered whenever a source gives them, provided (a) a unit below regiment size has a parent traced in the sources (otherwise notes only), (b) `echelon` is always filled (a missing value such as a platoon level is proposed as a vocabulary change, never left blank), and (c) a unit below battalion size carries a `unit_note` sentence that its coverage is incidental (absence is not evidence). Backfill of previously skipped small units: roadmap 415.

Rows are sorted by `unit_id`. Units with `record_status = placeholder` have no claim file; they exist so that `parent_unit_id`, command relations, `engaged_with` and `composing_units` ids resolve and so that coverage can be tracked (see "Placeholder units" in `docs/methodology.md`). A placeholder is not a claim about where the unit was. When a claim file is added for a placeholder, run `python scripts/promote_placeholders.py` (sets `record_status = active`). `scripts/validate.py` checks every parent id against `units.csv`, that `record_status` agrees with the existence of a claim file, that the nationality is a row of `data/nationalities.csv` and the unit id starts with that row's code, that `formed_date` is a real date with a source URL, and that `unit_name` is unique within a nationality. `python scripts/build.py` writes `build/coverage.csv` and `docs/coverage.md`.


### data/toe_templates.csv (hand-maintained; `schema/toe_templates.schema.json`; Task 3, 24 November 2026)

One official authorized table of organization per row: one issuing nationality, one formation type, one echelon, one edition. Modelled on `ship_classes.csv`, with edition dates. Primary key `template_id` (`TT0001` onward, never reused or renumbered); rows sorted by id; `template_name` unique within a nationality. The issuing `nationality` may differ from a using unit's nationality (a Canadian division on a British War Establishment), the same convention as `ship_classes.nationality` versus a ship's flag. Authorized figures live here, never on claims.

| column | type | required | meaning |
|---|---|---|---|
| `template_id` | string | yes | Stable id `TT0001` onward. |
| `template_name` | string | yes | Readable name, unique per nationality. |
| `nationality` | string | yes | Issuing nation (`data/nationalities.csv` name). |
| `domain` | string | yes | Vocabulary `domain`. The first seed is `ground`. |
| `echelon` | string | yes | Vocabulary `echelon`. The first seed is almost entirely `division`. |
| `formation_type` | string | yes | Vocabulary `formation_type`. This is not a column of `units.csv`. |
| `official_designation` | string | yes | The table's own name as the source cites it. |
| `edition_date` | string | no | Official date of this edition (`YYYY`, `YYYY-MM` or `YYYY-MM-DD`) when the source gives one. |
| `valid_from` | string | yes | First day this edition is treated as in force, `YYYY-MM-DD`. |
| `valid_to` | string | no | Last day in force, inclusive. Blank if no superseding edition is recorded. |
| `valid_to_basis` | string | yes | Vocabulary `relation_end_basis`. Use `open` when `valid_to` is blank. |
| `parent_template_id` | string | no | A documented variant of a stock table. A parent is itself not a variant. |
| `authorized_strength_json` | string | yes | JSON object of high-level authorized counts (see `docs/json_fields.md`). |
| `structure_summary` | string | no | Short prose summary of the authorized subordinate structure. Not a list of unit ids. |
| `reference_ids` | string | yes | Semicolon-separated `data/references_meta.csv` ids. The official table itself must be among them. |
| `template_note` | string | no | What the row does not cover, or why a variant exists. No figure that a reference does not give. |

`valid_to` may stay open even when a later edition exists, so a unit that is not sourced as reorganized can remain on the older table without a closed template interval.

Build output: `build/toe_templates.csv` (a copy).

### data/unit_toe.csv (hand-maintained; `schema/unit_toe.schema.json`; Task 3, 24 November 2026)

One sourced assignment of one unit to one TO&E template for one interval. Modelled on `unit_commanders.csv`, but simpler: no claims-join table and no conflict groups in v1. Primary key `assignment_id` (`UT0001` onward, never reused); rows sorted by id. Intervals for the same unit must not overlap. A unit with no row has no authorized table recorded, which is valid.

| column | type | required | meaning |
|---|---|---|---|
| `assignment_id` | string | yes | Stable id `UT0001` onward. |
| `unit_id` | string | yes | FK to `data/units.csv`. |
| `template_id` | string | yes | FK to `data/toe_templates.csv`. |
| `valid_from` | string | yes | First day the unit is on this table, `YYYY-MM-DD`. |
| `valid_from_basis` | string | yes | Vocabulary `relation_start_basis`. |
| `valid_to` | string | no | Last day, inclusive. |
| `valid_to_basis` | string | yes | Vocabulary `relation_end_basis`. Prefer `open` when `valid_to` is blank; do not use `open_at_last_claim`. |
| `conformance` | string | yes | Vocabulary `toe_conformance` (`standard`, `modified`, `unknown`). A `modified` row needs a note. |
| `confidence` | number | yes | Usual numeric tiers `0.3`, `0.5`, `0.7`, `0.9`: 0.3 a single source that this unit used this table; 0.5 a day-level conversion or edition date; 0.7 a second source family agrees. |
| `reference_ids` | string | yes | Sources that this unit was on this table in this interval. |
| `note` | string | no | Conversion remarks, or why conformance is `modified`. Inferred dates record old value, new value and reason. |

An assignment may begin after the template `valid_from` (a unit formed later). Canadian or Polish units may point at a British template. Kampfgruppen and other ad hoc units have no template. Ships stay on `ship_classes.csv`. Air establishments are not in the first seed.

Build output: `build/unit_toe.csv`, with the template name, nationality, designation, formation type, authorized personnel total and `authorized_strength_json` joined on.

### data/unit_lineage.csv (hand-maintained; `schema/unit_lineage.schema.json`)

Lineage links between unit records. A renamed, rebuilt or merged formation keeps its own record in `data/units.csv` (see [../docs/methodology.md](../docs/methodology.md), "One record per lineage page"); a row here says that the successor record continues the predecessor record, from when, of what kind and on what source. It is not a command relation and never changes a claim.

| column | type | required | meaning | constraints |
|---|---|---|---|---|
| `lineage_id` | string | yes | Stable key `UL001` onward. Never reused. | pattern `^UL\d{3,}$`, unique |
| `predecessor_unit_id` | string | yes | The earlier unit record. | a `unit_id` of `data/units.csv` |
| `successor_unit_id` | string | yes | The later unit record. | a `unit_id`, not the predecessor |
| `kind` | string | yes | How the successor continues the predecessor. | vocabulary `lineage_kind` |
| `effective_date` | string | yes | When the successor takes over the lineage. | `YYYY`, `YYYY-MM` or `YYYY-MM-DD`, 1939-1945; not before the predecessor's `formed_date` |
| `date_basis` | string | yes | Where the date comes from. | vocabulary `relationship_date_basis` |
| `reference_ids` | string | yes | `;`-separated reference ids. | each in `data/references_meta.csv` |
| `note` | string | no | What the source says (paraphrased) and any conflicting date. |  |

Rules checked by `scripts/validate.py` (through `scripts/lineage.py`): unique ids, sorted by `lineage_id`; no duplicate predecessor-successor pair; the links form no cycle (a unit cannot be its own ancestor); both ends exist. Both linked units carry a `unit_note` that names the other record. Build outputs `build/units.csv` and `build/units.json` repeat `data/units.csv` and add `predecessor_unit_ids` and `successor_unit_ids` (`;`-separated in the CSV, lists in the JSON), derived from this table.

**Nation codes added in leftovers-1115 task e (15 November 2026, Scott t421u).** `data/nationalities.csv` now also has `BUL` (Bulgaria), `FIN` (Finland), `HUN` (Hungary), `JPN` (Japan), `MCK` (Manchukuo), `NDH` (Independent State of Croatia), `ROM` (Romania), `SVK` (Slovakia) and `THA` (Thailand) in batch 1, and `BRA` (Brazil), `CHN` (China), `GRE` (Greece), `IND` (India), `PHL` (Philippines), `SOV` (Soviet Union) and `YUG` (Yugoslavia) in batch 2, and `CHE` (Switzerland), `ESP` (Spain), `IRL` (Ireland), `PRT` (Portugal), `SWE` (Sweden), `TUR` (Turkey) and `VIC` (Vichy France) in batch 3, and `ETH` (Ethiopia), `IRN` (Iran), `IRQ` (Iraq) and `MEX` (Mexico) on the branch allegiance-remaining (15 November 2026): three letters, the style of GER, POL, NOR, AUS and SAF (the two-letter codes CZ, FR, IT, NL, UK, US stay). `MCK`, `NDH`, `SOV` and `VIC` are choices for Scott to confirm. A unit id of such a nation starts with its code.

### data/nation_allegiance.csv (hand-maintained; `schema/nation_allegiance.schema.json`)

Added 15 November 2026 (Scott, t413u-t414u). Which side a nation stood on in a conflict, by period. One row per nation and period; a nation has several rows when its side changed. The single `alliance` column of `data/nationalities.csv` cannot say that Italy was neutral, then Axis, then co-belligerent, or that the United States was neutral until December 1941. Since the allegiance follow-up of 15 November 2026 (roadmap 384) the table is the only source of a nation's side: the `alliance` column of `data/nationalities.csv` was retired, the Italian Social Republic has its own code `RSI`, and `data/unit_allegiance_overrides.csv` (below) holds per-unit exceptions. The one consumer is the opponent check of `engaged_with` (`scripts/unit_refs.py`, through `allegiance.Resolver`).

| column | type | required | meaning | constraints |
|---|---|---|---|---|
| `nation` | string | yes | The `code` of a row of `data/nationalities.csv`. | foreign key `nationalities.code`; kind `nation` (not `ALL`) |
| `side` | string | yes | The side during the period. | vocabulary `allegiance_side`: `Allied`, `Axis`, `neutral`, `co-belligerent`, `non-aligned-belligerent` |
| `valid_from` | date | yes | First day of the period. | `YYYY-MM-DD`, not before the start of the conflict |
| `valid_to` | date | no | Last day of the period, inclusive; blank = open. For a nation's last row it is the end of the conflict for that nation as the sources date it, not a change of side. | `YYYY-MM-DD`, not before `valid_from` |
| `conflict` | string | yes | The conflict. | vocabulary `allegiance_conflict` (`WW2`: 1 September 1939 to 2 September 1945; `SJW2`, the Second Sino-Japanese War, 7 July 1937 to 2 September 1945, rows for `JPN` and `CHN` only; `side_on` answers for `WW2` unless asked for another conflict) |
| `reference_ids` | string | yes | `;`-separated reference ids. | each in `data/references_meta.csv` |
| `note` | string | no | What the source says (paraphrased); says so where a date is the start of the table (1 September 1939) instead of an event, or is uncertain. | |

Rules checked by `scripts/validate.py` (through `scripts/allegiance.py`): the nation exists and is a nation; the side and conflict are in their vocabularies; both dates are real and inside the conflict, with one exception: a `WW2` row may start before 1 September 1939 when it starts on or after 1 August 1939 and ends before 1 September 1939 (`PRE_CONFLICT_FLOOR` in `scripts/allegiance.py`, added 28 November 2026 on branch poland1939-oneplus-august; the only such rows are Germany, Axis, 1-31 August 1939, for the assembly against Poland, and Poland, Allied, 1-31 August 1939, added 28 November 2026 on branch poland1939-pism-25dp-august for the Polish mobilisation and covering deployment, with no code change); the rows of one nation and one conflict do not overlap (inclusive dates, an open-ended row must be the last); rows sorted by nation, then `valid_from`; every reference exists; every nation of kind `nation` has at least one row. **Gaps are allowed and mean "no status stated for these days"**, not neutrality: Italy has no row from 9 September to 12 October 1943 (armistice announced, co-belligerence not yet declared), and the UK, France and the Dominions start at their declaration of war, not on 1 September 1939. `allegiance.side_on(rows, nation, date)` answers a dated question. Code `FR` covers Free French and French Army formations only; Vichy France has no code and no row. Italy is split in two codes: `IT` (the Kingdom: Axis to 8 September 1943, co-belligerent from 13 October 1943) and `RSI` (the Italian Social Republic: Axis, 23 September 1943 to 29 April 1945); the rule is in the `note` of `IT` in `data/nationalities.csv`.

### data/unit_allegiance_overrides.csv (hand-maintained; `schema/unit_allegiance_overrides.schema.json`)

Added 15 November 2026 (roadmap 384, part 2). A dated exception to the nation table: one unit stood on a different side from its nation for a period (a formation that served with the other side's forces). **It wins over `data/nation_allegiance.csv` for that unit and those days**; outside its rows the nation's side applies. Populated only where the dataset already has a sourced case; **empty (header only) on 15 November 2026**, because no unit of the dataset has a recorded side different from its nation's (the candidates are listed in the changelog and roadmap 384). From 23 November 2026 (roadmap 410, question 3) it also holds the four multinational Allied headquarters (`ALL-AEAF-000H`, `ALL-AFHQ-000H`, `ALL-FAAA-001A`, `ALL-SHAEF-000H`): their nationality `ALL` is of kind `multinational`, which `nation_allegiance.csv` does not take, so each gets an `Allied` row for 1939-09-03 to 1945-09-02 here.

| column | type | required | meaning | constraints |
|---|---|---|---|---|
| `unit_id` | string | yes | The unit. | a `unit_id` of `data/units.csv` |
| `side` | string | yes | The side during the period. | vocabulary `allegiance_side` |
| `valid_from` | date | yes | First day. | `YYYY-MM-DD`, inside WW2 |
| `valid_to` | date | no | Last day, inclusive; blank = to the end of the war. | `YYYY-MM-DD`, not before `valid_from`, inside WW2 |
| `reference_ids` | string | yes | `;`-separated reference ids. | each in `data/references_meta.csv`; at least one |
| `note` | string | no | What the source says, and why the side differs from the nation's. | |

Rules checked by `scripts/validate.py` (through `scripts/allegiance.py`, `check_overrides`): the unit exists; the side is in the vocabulary; both dates are real and inside WW2; rows of one unit do not overlap (an open-ended row must be the last); rows sorted by `unit_id`, then `valid_from`; every reference exists. **Resolving a side:** `allegiance.Resolver.load().side(unit_id, date)` returns the unit override, else the nation's allegiance on that date, else `None` (a gap, or an unknown nation); `Resolver.camp(side)` folds `co-belligerent` into `Allied` and `neutral` or none into `None` for checks that ask whether two units fought on opposite sides.

### Coverage outputs (`build/coverage_by_unit.csv`, `build/coverage_by_month.csv`, `build/review_queue.csv`)

Derived by `scripts/coverage.py` during `scripts/build.py`; columns and ranking are defined in [../docs/coverage_report.md](../docs/coverage_report.md). They read the claims, units and reference families and change nothing.


## Military symbol codes (`data/sidc_function_map.csv`, `data/sidc_echelon_map.csv`, `data/sidc_codes.csv`; roadmap 410)

Added 23 November 2026 (Scott accepted the proposal, PR #134; design and questions in `docs/symbol_codes_proposal.md`, coverage in `docs/symbol_codes_coverage.md`). Every unit gets a MIL-STD-2525D / APP-6D 20-digit numeric SIDC, **derived, never entered** (no column in `units.csv`), by `scripts/sidc.py`:

| digits | field | value |
|---|---|---|
| 1-2 | version | `10` (2525D) |
| 3 | context | `0` reality |
| 4 | standard identity | side on the date, Allied viewpoint: Allied and co-belligerent `3` Friend, Axis `6` Hostile, neutral and non-aligned-belligerent `4` Neutral, no side `1` Unknown. Side = unit override (`data/unit_allegiance_overrides.csv`), else the nation row (`data/nation_allegiance.csv`); a date after the last row that applies keeps that row's side; a gap between rows has no side |
| 5-6 | symbol set | `10` land unit (ground and air units), `30` sea surface, `35` sea subsurface (from the rule) |
| 7 | status | `0` present; `4` present/destroyed on a claim whose `destroyed` flag is true (claims only) |
| 8 | HQ / task force / dummy | from the rule (`0`, `2` HQ, `4` task force, `6` task force HQ) |
| 9-10 | echelon amplifier | `amplifier_override` of the rule, else `data/sidc_echelon_map.csv`; `00` in symbol sets 30 and 35 |
| 11-16 | entity | from the rule |
| 17-20 | modifiers 1 and 2 | from the rule (`00` when blank) |

`data/sidc_function_map.csv` (`schema/sidc_function_map.schema.json`, hand-maintained): one row per rule; conditions `domain`, `echelon`, `ship_type`, `name_pattern` (case-insensitive regular expression in `unit_name`), outputs `symbol_set`, `entity`, `modifier1`, `modifier2`, `hq_tf_dummy`, `amplifier_override`; the first `function` row whose conditions hold wins, then the `addon` rows (land units only) add modifier 2 Airborne when blank and the task-force digit. The last function row, `GZ99`, has no condition (unspecified land unit). `data/sidc_echelon_map.csv` (`schema/sidc_echelon_map.schema.json`): one amplifier per echelon value. `data/sidc_codes.csv` (`schema/sidc_codes.schema.json`): the recorded code list, the JMSML 2525D codes of symbol sets 10, 30 and 35 with the milsymbol icon key.

Outputs: the `sidc` column of `build/all_claims.csv`, `build/all_claims.json` and `build/claims.geojson`; `build/unit_symbols.csv` (every domain): one row per unit and allegiance period, columns `unit_id`, `unit_name`, `nationality`, `domain`, `echelon`, `valid_from`, `valid_to` (blank = open: later dates keep the last side), `side`, `standard_identity`, `sidc` (status present), `function_rule`, `entity_label`. Periods follow the allegiance rows, not the unit's lifespan.

Validator (`check_sidc`): the three tables match their schemas; every rule compiles, its echelon and domain are valid, its entity and modifiers are codes of `data/sidc_codes.csv` in its symbol set; every echelon value has a two-digit amplifier; every unit matches a rule; every derived SIDC is 20 digits (errors). Warnings: a unit that falls through to `GZ99`; a claim with no side on its date (Unknown).

## nationalities columns (`data/nationalities.csv`)

Lookup table, hand-maintained, sorted by `code`. It is the single list of nations: `units.nationality`, `claims.nationality` and `operations.nationality_scope` are foreign keys to its `name`, and the adjective used in names (the derived display names of `engaged_with_names`, `composing_units_names` and the `higher_name` of `build/command_relations.csv`) comes from here instead of from code.

| column | meaning | constraints |
|---|---|---|
| `code` | Primary key: the prefix of every `unit_id` of this nation (GER, US, CAN, ...). | 2 to 4 capital letters; unique |
| `name` | The value used in the `nationality` columns and the lowercase folder under `data/claims/` (Germany, US, UK, Canada, ..., Allied). | unique; not `All` (reserved for operation scopes) |
| `adjective` | Adjective used in display names ("German", "British", "US"). | required |
| `alt_adjectives` | Further adjectives accepted when matching opponent and component names (the migration and the validator's name check), `;`-separated (US: American). | optional |
| `kind` | `nation`, or `multinational` for combined headquarters (vocabulary `nationality_kind`). | vocabulary |
| `note` | Scope of the row, folder and id conventions. | required |

How the former spellings map: the unit id prefix is `GER`, the nationality value is `Germany` (units, claims, folder `germany`) and the operation scope is now also `Germany` (it was `German`); "German" is only the adjective in names. The three `Allied` units (AFHQ, SHAEF, First Allied Airborne Army) keep the explicit value `Allied` of kind `multinational`: no source in the table says which nation staffed them, so no nationality was assigned.

## Nationality of Commonwealth and colonial units (Scott, 30 Dec 2026)

- Commonwealth and colonial units take the nationality of the country or colony they were raised in, under wartime polity names. Examples: `IND` India, `SAF` South Africa, `NGA` Nigeria, `GCO` Gold Coast, `NYA` Nyasaland, `KEN` Kenya, `SDN` Sudan, `BSO` British Somaliland, `NRH` Northern Rhodesia, `ETH` Ethiopia.
- Mixed formations (for example the 11th and 12th African Divisions, the East African brigades, Gazelle Force and Gideon Force), British headquarters groups and units whose origin is not stated stay `UK`.
- A new nation gets a three-letter code in `data/nationalities.csv`. The unit id starts with that code, and the claims folder is the nationality name in lower case (for example `data/claims/south africa`, `data/claims/northern rhodesia`).
- Codes added on the branch `playfair-vol1-claims`: `NGA`, `GCO`, `NYA`, `KEN`, `SDN`, `BSO`, `NRH`. `IND`, `SAF` and `ETH` already existed.
- Each new nation needs a row in `data/nation_allegiance.csv`. The Allied rows for the colonial nations copy the UK dates (1939-09-03 to 1945-09-02), are not separately sourced, and are open for sourcing later. The 2nd Ethiopian Battalion (`ETH-INF-ETH-2`) has an Allied override in `data/unit_allegiance_overrides.csv` for 1940-11-30 to 1941-02-03, because the Ethiopia row starts on 1941-02-04.
- Standing rule 32 in `docs/HANDOFF.md`.

## Foreign keys

The references between tables are declared as `foreignKeys` (Frictionless Table Schema style) in `claims.schema.json`, `units.schema.json` and `relations.schema.json`, and enforced by `scripts/validate.py` (a blank value is allowed; a `separator` marks a column that holds a list of keys; `alsoAllowed` names accepted extra values):

| from | column | to |
|---|---|---|
| claims | `unit_id`, `parent_unit_id` | units.`unit_id` |
| claims | `engaged_with`, `composing_units` (`;` lists; `unknown` also allowed) | units.`unit_id` |
| claims | `nationality` | nationalities.`name` |
| claims | `operation_id` | operations.`operation_id` |
| claims | `reference_ids` (`;` list) | references_meta.`reference_id` |
| units | `parent_unit_id`, `initial_parent_unit_id` | units.`unit_id` |
| units | `nationality` | nationalities.`name` |
| units | `ship_class_id` | ship_classes.`class_id` |
| nation_allegiance | `nation` | nationalities.`code` |
| unit_allegiance_overrides | `unit_id` | units.`unit_id` |
| unit_allegiance_overrides | `reference_ids` (`;` list) | references_meta.`reference_id` |
| nation_allegiance, unit_lineage | `reference_ids` (`;` list) | references_meta.`reference_id` |
| ship_classes | `nationality` | nationalities.`name` |
| ship_classes | `parent_class_id` | ship_classes.`class_id` |
| aircraft_types | `nationality` | nationalities.`name` |
| aircraft_types | `parent_type_id` | aircraft_types.`type_id` |
| operations | `parent_operation_id` | operations.`operation_id` |
| operations | `nationality_scope` | nationalities.`name` (or `All`) |
| operations, operation_relations | `reference_ids` (`;` list) | references_meta.`reference_id` |
| operation_relations | `from_operation_id`, `to_operation_id` | operations.`operation_id` |
| operation_exceptions | `claim_id` / `operation_id` | claims.`claim_id` / operations.`operation_id` |
| coordinate_exceptions | `claim_id`, `other_claim_id` | claims.`claim_id` |
| claim_key_exceptions | `claim_id`, `other_claim_id` | claims.`claim_id` |
| retired_claims | `replaced_by_claim_id` | claims.`claim_id` |
| retired_relations | `replaced_by_relation_id` | command_relations.`relation_id` |
| retired_tenures | `replaced_by_tenure_id` | unit_commanders.`tenure_id` |
| claims | `place_id` | places.`place_id` |
| places | `coord_reference_id` (blank for a hand-worked point) | references_meta.`reference_id` |
| place_merges | `merged_into_place_id` | places.`place_id` |
| claim_reference_roles | `claim_id` / `reference_id` | claims.`claim_id` / references_meta.`reference_id` |
| command_relations | `subject_unit_id`, `higher_unit_id` (blank only for an `unknown` placeholder) | units.`unit_id` |
| command_relation_claims | `relation_id` / `claim_id` | command_relations.`relation_id` / claims.`claim_id` |
| command_relation_overlaps | `relation_id_a`, `relation_id_b` | command_relations.`relation_id` |
| command_relation_overrides | `relation_id` | command_relations.`relation_id` |

Not foreign keys: `conflict_group_id` (a group exists as the set of claims that share the id), `engaged_note` and `composing_text` (free text; the validator checks they do not repeat the name of a unit that has an id). `claims.schema.json` also declares `repeatedColumns`: the columns repeated from the unit table on every claim (`unit_name`, `nationality`, `echelon`, `branch`) must equal `data/units.csv` (`theater` was repeated too until 9 November 2026; it is now per row, see "Theater" under Vocabularies). The primary keys of the side tables, and the natural keys declared as `uniqueTogether` (the command-relation tables), are checked for uniqueness.

## unit_id pattern

`NATION-TYPE-NUMBER+ECHELONLETTER`, all upper case.

- Nation: the `code` of the unit's row in `data/nationalities.csv`: `US`, `UK`, `CAN`, `GER`, `POL`, `FR`, `BEL`, `NL`, `CZ`, `ALL` (combined Allied headquarters such as SHAEF), and since 15 November 2026 `NOR`, `AUS`, `NZ`, `SAF`, `IT`, `RSI` (no unit yet; `IT` is the King's forces, `RSI` the Italian Social Republic, see the note of `IT`). The validator requires the prefix to equal the code of the unit's nationality. The id is an opaque stable key: the attributes it spells (nation, type, echelon letter) are not re-derived and the id is never renamed when they change.
- Type: `INF`, `ARM`, `ABN` (airborne), `TNK` (tank brigade), `PZ` (panzer), `SSPZ` (SS panzer), `SSPG` (SS panzergrenadier), `FJ` (Fallschirmjaeger, also Fallschirmjaeger corps), `LL` (Luftlande), `COR`, `ARMY`, `AG`, `PZG` (panzer group), `OBW` (OB West), `OKW`, `SHAEF`; placeholder additions: `VG` (Volksgrenadier division), `PG` (panzergrenadier), `SSGEB` (SS mountain), `SSGR` (SS grenadier), `LFD` (Luftwaffe field division), `RES` (reserve division), `DIV` (numbered or z.b.V. division), `PZB` (Panzer-Brigade), `PZA` (panzer army), `FJA` (parachute army), `AA` (Armee-Abteilung), `PZ`/`SSCOR`/`LFC` for panzer, SS and Luftwaffe field corps, `VAK` (Volks-Artillerie-Korps), `OBNW`/`WBN` (other HQs), `CDO` (commando brigade).
- Echelon letter: `G` army group, `A` army, `C` corps, `D` division, `B` brigade, `H` other HQ (vocabulary `echelon_id_letter`). A regiment, a regiment-sized battle group (Kampfgruppe) and a battalion have **no** echelon letter: they are identified by the type code and the name or number (`GER-FJR-006`, `GER-KG-FREY`, `GER-SSHPZ-101`). The validator checks one direction: an id that ends in a digit and one of the six letters must have the matching echelon (so `...D` is a division). Divisions and larger formations that are only a placeholder may also be without a letter (for example `GER-DIV-172`; ids are never renamed). The one exception is the combat command: `US-CCA-002D` and `US-CCR-004D` end in the `D` of the division they belong to, and their echelon is `regiment/battle_group` (pattern `combat_command_pattern`).
- Examples: `US-INF-029D`, `GER-PZ-021D`, `UK-ARM-011D`, `CAN-INF-003D`, `GER-SSPZ-001C` (I SS Panzer Corps), `GER-SSPZ-001D` (1st SS Panzer Division).
- Units without a number use a word: `GER-PZ-LEHRD` (Panzer Lehr), `UK-ARM-GRDD` (Guards Armoured), `GER-PZG-WESTA` (Panzer Group West), `GER-AG-00BG` (Army Group B).
- Battle groups and combat commands: `GER-KG-<NAME>` for a Kampfgruppe (for example `GER-KG-FREY`; unnamed ones use a number or parent code, for example `GER-KG-265`, `GER-KG-002PZ`) and `US-CCA-002D` for Combat Command A of the 2nd Armored Division. Their `echelon` is `regiment/battle_group` and the units.csv `parent_unit_id` points at the parent division (the organic parent).
- A regiment or battalion that is only an opponent or a component has no echelon letter and the type names the arm: `GER-FJR-006` (6th Fallschirmjäger Regiment, echelon `regiment/battle_group`, the one value for a regiment and a regiment-sized battle group), `GER-SSHPZ-101` (SS Heavy Panzer Battalion 101, echelon `battalion`). Both placeholders keep their letterless ids because that is the convention, not an omission (review item 6).
- The id is the same on every row of the unit and equals the claim file name.

**US Marine Corps ground ids (Guadalcanal pilot, 25 November 2026, branch `guadalcanal-pilot`).** These are additions to the pattern above, not a renaming of any existing id. The nation prefix is `US`. The type token begins with `MAR` so that Marine formations are not confused with Army formations of the same number: **`US-INF-001D` and `US-INF-002D` are the Army 1st and 2nd Infantry Divisions (Western Front) and must never be reused for the 1st or 2nd Marine Division.** Branch is `Marines`. Domain for units ashore is `ground`.

| Unit | Pattern | Example |
|---|---|---|
| Marine division | `US-MAR-<nnn>D` | `US-MAR-001D` (1st Marine Division), `US-MAR-002D` (2nd Marine Division) |
| Marine infantry or artillery regiment (no echelon letter) | `US-MAR-<nnn>` | `US-MAR-001` (1st Marines), `US-MAR-011` (11th Marines, artillery) |
| Raider battalion | `US-MARRAID-<nnn>` | `US-MARRAID-001` (1st Raider Battalion) |
| Parachute battalion | `US-MARPARA-<nnn>` | `US-MARPARA-001` |
| Defense battalion | `US-MARDEF-<nnn>` | `US-MARDEF-003` |
| Tank battalion | `US-MARTK-<nnn>` | `US-MARTK-001` |
| Engineer, pioneer, or aviation-engineer battalion | `US-MARENG-<nnn>`, `US-MARPIO-<nnn>`, `US-MARAEN-<nnn>` | `US-MARENG-001` |
| Amphibian tractor battalion | `US-MARAMTR-<nnn>` | `US-MARAMTR-001` |
| Special weapons, service, or medical battalion | `US-MARSW-<nnn>`, `US-MARSVC-<nnn>`, `US-MARMED-<nnn>` | `US-MARMED-001` |
| Barrage balloon squadron | `US-MARBBS-<nnn>` | `US-MARBBS-003` (echelon `other`) |
| An organic battalion located apart from its regiment | `US-MARBN-<reg>-<bn>` | `US-MARBN-7-1` (1st Battalion, 7th Marines), only when a source locates that battalion separately |

The Americal Division (not yet numbered 23rd Infantry in this campaign) is `US-AMER-001D`, type `AMER`, not `US-INF-023D`. Army infantry regiments follow the existing letterless pattern: `US-INF-164` (164th Infantry). An Army infantry battalion located apart from its regiment is `US-INFBN-<reg>-<bn>` (zero-padded three-digit regiment number), for example `US-INFBN-027-1` (1st Battalion, 27th Infantry), only when a source locates that battalion separately. This parallels `US-MARBN-<reg>-<bn>`. Independent Army field-artillery, engineer and coast-artillery units use `US-FA-<nnn>`, `US-ENG-<nnn>`, `US-CA-<nnn>`. Naval Construction Battalions (Seabees) ashore are `US-NCB-<nnn>`, domain `ground`, branch `Navy` (the same “ashore even if naval” rule as German coastal artillery). Divisional Army field-artillery, engineer combat, and cavalry reconnaissance units use the same `US-FA-<nnn>`, `US-ENG-<nnn>` and `US-CAV-<nnn>` patterns. The Americal Division’s Mobile Combat Reconnaissance Squadron (later 21st Cavalry Reconnaissance Troop) is `US-CAV-021`; the 25th Division’s Cavalry Reconnaissance Troop is `US-CAV-025`.

**Japanese Army and Navy ground ids (same pilot).** The nation prefix is `JPN` (the code already in `data/nationalities.csv`; folder `japan`). Domain for units ashore is `ground`.

| Unit | Pattern | Example |
|---|---|---|
| Area army or army | `JPN-ARMY-<nnn>A` | `JPN-ARMY-017A` (17th Army), `JPN-ARMY-008A` (8th Area Army) |
| Infantry division | `JPN-INF-<nnn>D` | `JPN-INF-002D` (2nd Division), `JPN-INF-038D` (38th Division) |
| Brigade | `JPN-BDE-<nnn>B` | `JPN-BDE-035B` (35th Infantry Brigade, Kawaguchi) |
| Infantry regiment (no echelon letter) | `JPN-INF-<nnn>` | `JPN-INF-124` (124th Infantry) |
| Named detachment or *shitai* | `JPN-DET-<NAME>` | `JPN-DET-ICHIKI` (Ichiki Detachment). Do not invent a division for a detachment. |
| Special Naval Landing Force ashore | `JPN-SNLF-<NAME>` | Taken from a Japanese official source, not guessed |
| Naval construction or guard unit ashore | `JPN-NCU-<nnn>`, `JPN-NGU-<nnn>` | e.g. `JPN-NCU-011` (11th Construction Unit), domain `ground`, branch `Navy` |
| Independent mountain artillery regiment (no echelon letter) | `JPN-ART-<nnn>` | `JPN-ART-010` (10th Independent Mountain Artillery Regiment) |
| Independent mountain artillery battalion | `JPN-ARTBN-<nnn>` | `JPN-ARTBN-020` |
| Engineer regiment (no echelon letter) | `JPN-ENG-<nnn>` | `JPN-ENG-038` (38th Engineer Regiment) |

Coastwatchers of the RAN / Allied Intelligence Bureau (Organisation Ferdinand) use `AUS-CW-000H` (echelon `other`). British Solomon Islands Protectorate district officers and scouts use `UK-BSIP-000H` (nationality `UK`; there is no separate Solomon Islands nationality).

**Split-unit detachments (27 November 2026, branch `pacific-schema-cleanup`).** When only part of a unit is at a place — a named company, battery, platoon, or a shore detachment of a carrier squadron — do not add a column for that element. Create a child unit id only for a named, sustained detachment that operates independently for an extended period (the same rule as an Army or Marine battalion located apart from its regiment: `US-INFBN-<reg>-<bn>`, `US-MARBN-<reg>-<bn>`). Otherwise pin the parent unit and name the detached element in `location_qualifier` and `notes` (for example A Company of the 2nd Amphibian Tractor Battalion on Tulagi, or a dated shore detachment of a carrier squadron). The claim then locates the parent by that named element; it does not imply that the rest of the parent was at the same place.

**Poland 1939 campaign ids (27 November 2026, branch `poland-1939`; Scott t671u).** These are additions to the pattern above, not a renaming of any existing id. The Polish nation prefix is `POL` (folder `poland`). The Soviet prefix is `SOV` (Scott confirmed the code on 27 November 2026; folder `soviet union`, the lower-case nationality name). The Slovak prefix is `SVK` (the code already stood in `nationalities.csv` from 15 November 2026; Scott confirmed its use for Field Army Bernolák on 28 November 2026, t677u; folder `slovakia`). German units keep the existing `GER-` patterns, with one addition for the 1939 light divisions. **Do not reuse `POL-ARM-001D` (1st Polish Armoured Division, formed 1942) or `POL-ABN-001B` (1st Polish Independent Parachute Brigade, formed 1941) for 1939 formations.** The 10th Motorized Cavalry Brigade of 1939 has its own id and a lineage row pointing to `POL-ARM-001D`.

| Unit | Pattern | Example |
|---|---|---|
| Polish high command (Naczelny Wódz) | `POL-NW-000H` | echelon `other` or the army-group equivalent documented on the row |
| Polish named army | `POL-ARMY-<NAME>` (ASCII name token, no echelon letter, because the token is a name not a number) | `POL-ARMY-POZNAN` (Army Poznań), `POL-ARMY-KRAKOW`, `POL-ARMY-LODZ`, `POL-ARMY-MODLIN`, `POL-ARMY-POMORZE`, `POL-ARMY-KARPATY`, `POL-ARMY-PRUSY`, `POL-ARMY-LUBLIN`, `POL-ARMY-WARSZAWA` |
| Polish independent operational group | `POL-OG-<NAME>` | `POL-OG-NAREW`, `POL-OG-WYSZKOW`, `POL-OG-POLESIE` |
| Polish infantry division | `POL-INF-<nnn>D` | `POL-INF-014D` (14th Infantry Division) |
| Polish independent cavalry brigade | `POL-CAV-<CODE>B` | `POL-CAV-WKPB` (Wielkopolska Cavalry Brigade), `POL-CAV-POMB`, `POL-CAV-NOWB`, `POL-CAV-WOLB`, `POL-CAV-MAZB`, `POL-CAV-SUWB`, `POL-CAV-WILB`, `POL-CAV-KREB`, `POL-CAV-PODB` (Podolska), `POL-CAV-PODLB` (Podlaska), `POL-CAV-KRAKB` |
| Polish motorized or armoured-motorized brigade | `POL-MOT-010B`, `POL-ARM-WARB` | 10th Motorized Cavalry Brigade; Warsaw Armoured-Motorized Brigade. Not `POL-ARM-001D`. |
| Soviet front (≈ army group) | `SOV-FR-<CODE>G` | `SOV-FR-BELG` (Belorussian Front), `SOV-FR-UKRG` (Ukrainian Front) |
| Soviet army | `SOV-ARMY-<nnn>A` | `SOV-ARMY-004A` |
| Soviet rifle or cavalry division | `SOV-RIF-<nnn>D`, `SOV-CAV-<nnn>D` | |
| Soviet independent tank brigade | `SOV-TNK-<nnn>B` | type `TNK` already means a tank brigade |
| German light (leichte) division | `GER-LT-<nnn>D` | `GER-LT-001D` (1st Light Division). Do not put 1939 claims on the later panzer id of the same formation; record the redesignation in `data/unit_lineage.csv`. |
| Slovak field army | `SVK-ARMY-BERNOLAK` | Field Army Bernolák (Scott confirmed use of the existing `SVK` code on 28 November 2026, t677u; folder `slovakia`) |
| Slovak infantry division | `SVK-INF-<nnn>D` | `SVK-INF-001D` (1st Infantry Division Jánošík) |
| Slovak mobile group | `SVK-RG-KALIN` | Mobile Group Kalinčiak (named group, no echelon letter) |

Polish 1939 air and naval units follow the existing air and naval patterns (`POL-SQN-`, `POL-DD-` and so on). The destroyers already in the table under the Peking Plan keep those ids; new 1939 home-waters ships (for example ORP *Wicher* and ORP *Gryf*) get new ids. Luftwaffe and Kriegsmarine units follow the existing German air and naval patterns.

**Naval and air id patterns (approved by Scott 15 November 2026 for the Normandy air and naval pass; `docs/normandy_air_naval_plan.md` section 4; extended 16 November 2026, decisions F1–F21, chunk 3a; extended again 16 November 2026, ND1–ND5, chunk 3b; extended again 16 November 2026, G1–G8, chunk 3c); extended 17 November 2026, decisions H1–H12, chunk 4).** The nation prefix is the `code` of the unit's nationality (so the squadron ids have the form `CAN-SQN-401`, `POL-SQN-302`, `NOR-SQN-331`, `AUS-SQN-453`, `NZ-SQN-485`); the validator requires it. The number is the unit's own number, zero-padded as in the examples; none of these ids has an echelon letter.

| Unit | Pattern | Example |
|---|---|---|
| Royal Navy destroyer, minesweeping, landing-craft and coastal-forces flotillas (echelon `naval_division`) | `UK-DF-<nn>`, `UK-MSF-<nn>` (fleet, MMS and BYMS flotillas; the 101-series numbers do not clash with the fleet flotillas), `UK-MLF-<nn>` (LCT, LCI, support, assault/LCA and build-up flotillas; G3, Scott, 16 November 2026), `UK-CF-<nn>` (**MTB flotillas only**; Scott, 16 November 2026, F7) | `UK-MSF-01`, `UK-MSF-101`, `UK-CF-55` |
| Motor-launch (and HDML) flotillas (echelon `naval_division`) | `UK-CML-<nn>` (new, 16 November 2026, F7) | `UK-CML-01`, `UK-CML-103` |
| Coastal-force gunboat flotillas (echelon `naval_division`) | `UK-MGBF-<nn>`, `UK-SGBF-<nn>` (new, 16 November 2026, F7) | `UK-MGBF-01`, `UK-SGBF-01` |
| RCN coastal-force (MTB) flotillas | `CAN-CF-<nn>` (same nationality rule as `CAN-MSF-31`; F10) | `CAN-CF-29`, `CAN-CF-65` |
| LL (magnetic) minesweeping-trawler groups (echelon `naval_division`) | `UK-LLG-<nnn>` (new, 16 November 2026, F6) | `UK-LLG-131` |
| US YMS sweep units (echelon `naval_division`) | `US-YMSU-<n>` (new, 16 November 2026, F12) | `US-YMSU-4`, `US-YMSU-5` |
| US LST divisions (echelon `naval_division`) | `US-LSTD-<nn>` (F19; used in chunk 3b) | `US-LSTD-21`, `US-LSTD-101` |
| Assault groups (echelon `task_group`) | `UK-AG-<letter+n>` (F16; used in chunk 3b, including Force O's O-4, ND3) | `UK-AG-S1`, `UK-AG-O4` |
| Landing-craft squadrons (echelon `naval_squadron`) | `UK-LCS-<letter or n>` for lettered or numbered squadrons (F16); qualified `UK-LCS-S-LST`, `UK-LCS-S-SUP`, `UK-LCS-J4-SUP`, `UK-LCS-G-SUP` for unlettered squadrons (ND2); qualified `UK-LCS-A-BU`, `UK-LCS-D-BU`, `UK-LCS-E-BU` and `UK-LCS-U-LB` for build-up and barge squadrons whose letter clashes with a 3b LCT or LCI squadron (G1, Scott, 16 November 2026) | `UK-LCS-T`, `UK-LCS-C`, `UK-LCS-A-BU` |
| RN LST flotillas (echelon `naval_division`) | `UK-LSTF-<nn>` (F16; do not reuse `UK-MLF-`) | `UK-LSTF-01` |
| RCN landing-craft flotillas (echelon `naval_division`) | `CAN-MLF-<nnn>` (same nationality-prefix rule as `CAN-CF-29` and `CAN-MSF-31`; used in chunk 3b for the RCN-manned 260th, 261st and 264th LCI(L) flotillas) | `CAN-MLF-260` |
| RN landing-barge flotillas (LBV, L.B. (S and R), LBF; echelon `naval_division`) | `UK-LBF-<nn>` (new, 16 November 2026, G2; do not reuse `UK-MLF-`, which clashes with LCT numbers) | `UK-LBF-01`, `UK-LBF-30` |
| US bomb group, troop carrier group, fighter group | `US-BG-<nnn>`, `US-TCG-<nnn>`, `US-FG-<nnn>` (existing); a provisional group takes the suffix `P` (`US-BG-801P`, 801st Bombardment Group (Provisional), chunk 8c-2, 22 November 2026) | `US-FG-366`, `US-BG-801P` |
| US squadron (fighter, bomb, troop carrier) | `US-FS-<nnn>`, `US-BS-<nnn>`, `US-TCS-<nnn>` | `US-FS-390` |
| US numbered air force (echelon `air_force`) | `US-AF-<nnn>` (new, 17 November 2026, J2) | `US-AF-009` |
| US bomber, troop carrier and air defense commands (echelon `air_division`) | `US-BOMCMD-<nnn>`, `US-TCCMD-<nnn>`, `US-ADCMD-<nnn>` (new, 17 November 2026, J2; same style as the existing `US-FTRCMD-009`) | `US-BOMCMD-009`, `US-TCCMD-009`, `US-ADCMD-009` |
| US tactical air command (echelon `air_division`) | `US-TAC-<nnn>C` (existing form of `US-TAC-009C`; J2) | `US-TAC-019C` |
| US bomb, fighter and troop carrier wings (echelon `air_wing`) | `US-BW-<nnn>`, `US-FW-<nnn>`, `US-TCW-<nnn>` (new, 17 November 2026, J2) | `US-BW-097`, `US-FW-303`, `US-TCW-050` |
| US reconnaissance group, photo or tactical (echelon `air_group`) | `US-RG-<nnn>` (new, 17 November 2026, J2) | none yet (`US-RG-010`, `US-RG-067` are the form) |
| US tactical and photo reconnaissance squadrons | `US-TRS-<nnn>`, `US-PRS-<nnn>` (new, 17 November 2026, J2; separate prefixes because the 15th TRS and the 15th PRS are different squadrons) | none yet (`US-TRS-012`, `US-PRS-155`) |
| US night fighter and liaison squadrons | `US-NFS-<nnn>`, `US-LS-<nnn>` (new, 17 November 2026, J2) | none yet (`US-NFS-422`, `US-LS-153`) |
| US provisional pathfinder units | `US-PFS-<nnn>`, `US-PFG-<nnn>` (new, 17 November 2026, J2) | none yet (`US-PFS-001`) |
| RAF group and wing (RAF group = `air_wing`, RAF wing = `air_group`) | `UK-GRP-<nnn>`, `UK-WG-<nnn>` (used from 17 November 2026, chunk 6a, K2; the Coastal Command groups `UK-GRP-015`, `-016`, `-018`, `-019`, `-106` from 8g; the RCAF wings 126, 127, 143 and 144 take `CAN-WG-<nnn>`, K2) | `UK-GRP-085`, `UK-WG-137`, `CAN-WG-126`, `UK-WG-136` |
| Squadron of any air force | `<NAT>-SQN-<nnn>` with the squadron's flag (used from chunk 6a, K2) | `UK-SQN-088`, `FR-SQN-342`, `NL-SQN-320`, `POL-SQN-305`, `AUS-SQN-464`, `NZ-SQN-487`, `NOR-SQN-331`, `BEL-SQN-349`, `CZ-SQN-310`, `NZ-SQN-485`, `FR-SQN-345`, `AUS-SQN-456` |
| Fleet Air Arm squadron | `UK-FAA-<nnn>` (never `UK-SQN`, so the numbers cannot clash; used from chunk 6a, K9) | `UK-FAA-808` |
| RAF tactical air force (echelon `air_force`) | `UK-TAF-<nnn>` (new, 17 November 2026, K1) | `UK-TAF-002` |
| RAF Fighter Command, including its ADGB period (echelon `air_force`) | `UK-FTRCMD-000H`, one continuous unit (new, 17 November 2026, K1; the J11 style) | `UK-FTRCMD-000H` |
| Allied Expeditionary Air Force (echelon `other`, the SHAEF form) | `ALL-AEAF-000H` (new, 17 November 2026, K3) | `ALL-AEAF-000H` |
| US Strategic Air Forces in Europe (echelon `other`, the AEAF/SHAEF form) | `US-USSTAF-000H` (chunk 8 decision M2, Scott, 19 November 2026; in use from 8a) | `US-USSTAF-000H` |
| Eighth Air Force, VIII Fighter Command, bombardment divisions, photographic wing (chunk 8 decision M2; `US-AF-008`, `US-FTRCMD-008` and `US-RW-325` in use from 8b, 21 November 2026; `US-BD-1` in use from 8c, `US-BD-2` and `US-BD-3` planned for 8d-8e; `US-AFSC-008`, VIII Air Force Service Command, `air_division`, placeholder from 8c; `US-AFCC-008`, VIII Air Force Composite Command, `air_division`, active from 8c-2, 22 November 2026) | `US-AF-008` (`air_force`), `US-FTRCMD-008` (`air_division`, the `US-FTRCMD-009` style), `US-BD-<n>` (1st-3rd Bombardment Divisions, `air_division`), `US-RW-325` (325th Photographic Wing, `air_wing`), `US-AFSC-008` (VIII Air Force Service Command, `air_division`), `US-AFCC-008` (VIII Air Force Composite Command, `air_division`) | `US-BD-1`, `US-RW-325`, `US-AFSC-008`, `US-AFCC-008` |
| RAF Bomber, Coastal and Transport Commands (echelon `air_force`, the `UK-FTRCMD-000H` form; M2, in use from 8a) | `UK-BOMCMD-000H`, `UK-CSTCMD-000H`, `UK-TPTCMD-000H` | `UK-BOMCMD-000H` |
| No. 6 (RCAF) Group (M2; planned for 8f) | `CAN-GRP-006` (the K2 nationality rule, as `CAN-WG-126`) | `CAN-GRP-006` |
| US Navy Fleet Air Wing 7 and its patrol-bomber squadrons (M2, M10; in use from 8g, 23 November 2026: `US-FAW-007`, `US-VB-103`, `US-VB-105`, `US-VB-110`, branch Navy; the 1944 designation VB is kept, VPB came on 1 October 1944) | `US-FAW-007` (`air_wing`), `US-VB-<nnn>` (`air_squadron`) | `US-VB-103` |
| US Navy carrier air group and embarked combat squadrons (option b, 26 November 2026, branch `guadalcanal-carrier-air-missions`). The 1942 ship air group is `US-CVG-<hull>` of the carrier (for example `US-CVG-003` is Saratoga Air Group, not the later CVG-3 designation). When official sources number the group itself (Air Group 10 on *Enterprise* in October–November 1942, whose squadrons Cressman writes as VB 10, VS 10 and VT 10), the id uses that group number (`US-CVG-010`). Squadron prefixes are the 1942 Navy type letters, zero-padded to three digits: `US-VF-<nnn>` (fighting), `US-VB-<nnn>` (bombing; the same prefix as the FAW-7 patrol-bomber squadrons — those land-based rows stay `US-VB-103` / `105` / `110` and are not carrier squadrons), `US-VS-<nnn>` (scouting), `US-VT-<nnn>` (torpedo). | `US-CVG-<hull-or-group>` (`air_group`, branch Navy), `US-VF-<nnn>`, `US-VB-<nnn>`, `US-VS-<nnn>`, `US-VT-<nnn>` (`air_squadron`, branch Navy) | `US-CVG-003`, `US-CVG-010`, `US-VF-005`, `US-VB-003`, `US-VS-010`, `US-VT-008` |
| RAF small air units, echelon `air_flight` (M5 widened to rule 26, Scott, 19 November 2026; in use from 8a) | numbered flights `UK-FLT-<nnnn>`; group communication flights `UK-COMMFLT-<nnn>` (the group number; not `UK-CF-`, which is MTB flotillas); servicing echelons `UK-SE-<nnnn>` (the printed number: 6nnn in No. 38 Group, 8nnn in Coastal Command (8g, the squadron number plus 8000), 9nnn elsewhere); air-sea rescue marine craft units `UK-MCU-<nn>` (the unit number, two digits; branch Air Force, domain `air`; in use from 8g, 23 November 2026; question on echelon and domain in pr_chunk8g.md); a group servicing section `UK-SERVSEC-<nnn>`; development units `UK-DU-<abbreviation>`; glider servicing units `UK-GSU-<nnn>` and `UK-GSU-<nnn>-HG` for the separately listed "(H G)" unit of the same number; mobile parachute servicing units `UK-MPSU-<nnn>`; heavy glider maintenance units `UK-HGMU-<nnn>`; forward staging posts `UK-FSP-<nnn>` | `UK-FLT-1692`, `UK-COMMFLT-100`, `UK-SE-9192`, `UK-SE-8059`, `UK-MCU-02`, `UK-DU-PRDU`, `UK-SERVSEC-100`, `UK-DU-BSDU`, `UK-GSU-009`, `UK-GSU-009-HG`, `UK-MPSU-001`, `UK-HGMU-001`, `UK-FSP-091` |
| RAF Regiment squadrons (domain `ground`, echelon `company`, branch Air Force; rules 23 and 26; in use from 8a) | `UK-RAFREGT-<nnnn>` | `UK-RAFREGT-2754` |
| RAF wing No. 80 (Signals) Wing (`air_group`; M2) | `UK-WG-080` (the `UK-WG-<nnn>` pattern) | `UK-WG-080` |
| Fleet Air Arm naval fighter wing (echelon `air_group`, branch Navy) | `UK-NFW-<nnn>` (new, 17 November 2026, K9) | `UK-NFW-003` |
| US Navy cruiser-scouting (VCS) squadron | `US-VCS-<nnn>` (new, 17 November 2026, K9) | `US-VCS-007` |
| Luftwaffe commands (L1, 18 November 2026; the pilot's echelon letters kept) | `GER-FLK-<nnn>C` Fliegerkorps (`air_corps`); `GER-FLD-<nnn>D` Fliegerdivision, `GER-JD-<nnn>D` Jagddivision (`air_division`); `GER-FLF-<NAME>` Fliegerführer, `GER-JAFU-<NAME>` Jagdfliegerführer, `GER-JABF-<NAME>` Jagdabschnittsführer (`air_division`) | `GER-FLK-009C`, `GER-FLD-002D`, `GER-JD-004D`, `GER-FLF-WEST`, `GER-JAFU-BRET`, `GER-JABF-BDX` |
| Luftwaffe Gruppen without a Geschwader, and the Gruppen of other Geschwader (L6, 18 November 2026) | `GER-AGR-<nnn>` Aufklärungsgruppe, `GER-NAGR-<nnn>` Nahaufklärungsgruppe, `GER-FAGR-<nnn>` Fernaufklärungsgruppe; `GER-<type>GR-<nnn>-<n>` (type letters of the Geschwader: `KG`, `ZG`, `SG`, `TG`, ...) | `GER-AGR-123`, `GER-NAGR-013`, `GER-FAGR-005`, `GER-KGGR-026-1`, `GER-ZGGR-001-3`, `GER-SGGR-004-3`, `GER-TGGR-004-4` |
| Luftwaffe reconnaissance and weather Staffeln (L5, 18 November 2026) | `GER-FAST-<nnn>-<n>` for <n>.(F)/<nnn> (also a Staffel of a Fernaufklärungsgruppe), `GER-NAST-<nnn>-<n>`, `GER-WEKUSTA-<nnn>` | `GER-FAST-123-4`, `GER-FAST-005-4`, `GER-NAST-013-3`, `GER-WEKUSTA-051` |
| Luftwaffe Lehrgeschwader and Schnellkampfgeschwader, and an Einsatzstaffel (chunk 7b, 19 November 2026) | `GER-LG-<nnn>`, `GER-LGGR-<nnn>-<n>`; `GER-SKG-<nnn>`, `GER-SKGGR-<nnn>-<n>`; an Einsatzstaffel takes the Staffel pattern with the suffix `E` | `GER-LG-001`, `GER-LGGR-001-2`, `GER-SKGGR-010-1`, `GER-KGST-101-E` (Einsatzstaffel/KG 101) |
| Luftwaffe Nachtjagdgeschwader and Jagdgruppe West (chunk 7c, 19 November 2026) | `GER-NJG-<nnn>`, `GER-NJGGR-<nnn>-<n>` (the Jagdgeschwader pattern `GER-JG-<nnn>`, `GER-JGGR-<nnn>-<n>` as before); `GER-JGR-WEST` (L6) | `GER-NJG-005`, `GER-NJGGR-004-2`, `GER-JG-002`, `GER-JGGR-026-1`, `GER-JGR-WEST` |
| Luftwaffe Staffel (only where a second source confirms it; otherwise the unit stops at Gruppe) | `GER-JGST-<nnn>-<n>` (type letters follow the Geschwader, `JG`, `KG`, ...) | `GER-JGST-026-4` (4./JG 26), `GER-JGST-011-10` (10./JG 11, a Staffel directly under its Geschwader; chunk 7d, 19 November 2026); Geschwader `GER-JG-026`, Gruppe `GER-JGGR-026-2` (existing) |
| Luftwaffe ground organisation (Luftwaffe ground count G1-G13, 19 November 2026; domain `ground`) | `GER-LGK-<NAME>` Luftgau-Kommando (`corps`; a name code, so no echelon letter); `GER-FLAKD-<nnn>D` Flak-Division; `GER-FLAKB-<nnn>B` Flak-Brigade; `GER-FLAKK-<nnn>C` Flakkorps; `GER-FLAKSR-<nnn>` Flak-Sturm-Regiment (`regiment/battle_group`, so no echelon letter); `GER-FLAKA-<nnn>` Flak-Abteilung by its own number and `GER-FLAKA-<nnn>-<n>` Abteilung n of Flak-Regiment nnn (`battalion`); `GER-FLAKR-<nnn>` Flak-Regiment (`regiment/battle_group`, in use from G-c) | `GER-LGK-WFR`, `GER-LGK-BNF`, `GER-FLAKD-013D`, `GER-FLAKB-018B`, `GER-FLAKK-003C`, `GER-FLAKSR-003`, `GER-FLAKA-266`, `GER-FLAKA-020-1`, `GER-FLAKR-155`, `GER-FLAKA-155-4`; existing `GER-FJFLAK-003` (Fallschirm-Flak-Abteilung 3) |
| Kriegsmarine S-boat and minesweeper flotillas (echelon `naval_division`) | `GER-SBF-<nnn>`, `GER-MSF-<nnn>` (approved 15 November 2026; used in chunk 4) | `GER-SBF-002`, `GER-MSF-036` |
| Kriegsmarine destroyer flotilla (echelon `naval_division`) | `GER-ZF-<nnn>` (new, 17 November 2026, H2) | `GER-ZF-008` |
| Räumbootsflottille (echelon `naval_division`) | `GER-RBF-<nnn>` (new, 17 November 2026, H2) | `GER-RBF-004` |
| Vorpostenflottille (echelon `naval_division`) | `GER-VPF-<nnn>` (new, 17 November 2026, H2) | `GER-VPF-015` |
| U-Bootsjagdflottille (echelon `naval_division`) | `GER-UJF-<nnn>` (new, 17 November 2026, H2) | `GER-UJF-014` |
| Sperrbrecherflottille (echelon `naval_division`) | `GER-SPF-<nnn>` (new, 17 November 2026, H2; do not reuse `GER-SBF-`, which is S-boats) | `GER-SPF-006` |
| Artillerieträgerflottille (echelon `naval_division`) | `GER-ATF-<nnn>` (new, 17 November 2026, H2) | `GER-ATF-002` |
| 6. Sicherungsflottille (echelon `naval_division`) | `GER-SICF-006` (new, 17 November 2026, H2; not `GER-SBF-`) | `GER-SICF-006` |
| Sicherungs-Division (echelon `naval_squadron`) | `GER-SD-<n>` (no `D` letter; new, 17 November 2026, H2). H2 recommended `task_group`; `naval_squadron` is used so the unit outranks its flotillas and is outranked by BdS West (`task_group`) and MGK West (`fleet`) | `GER-SD-002` |
| U-boat flotilla (echelon `naval_division`) | `GER-SSF-<nnn>` (new, 17 November 2026, H2) | `GER-SSF-009` |
| KdK flotilla (echelon `naval_division`) | `GER-KKF-<nnn>` (new, 17 November 2026, H2) | `GER-KKF-361` |
| Kriegsmarine commands (FdS, coast admirals, BdS, FdU West, KdK; echelon `task_group`) | type + `000H`, following `GER-MGW-000H` (H2). H2 recommended `other`; `task_group` is used so the validator naval hierarchy holds (fleet > task_group > naval_squadron > naval_division). The final `H` is not an echelon letter on a naval-ladder unit (`naval_exempt`), as with `GER-MGW-000H` | `GER-FDS-000H`, `GER-KAK-000H`, `GER-BDSW-000H`, `GER-FDUW-000H`, `GER-KDK-000H` |
| Seekommandanten and K-Stab West (echelon `naval_squadron`) | type + `000H` (H2). H2 recommended `other`; `naval_squadron` is used for the same ladder reason. Existing `GER-KSN-000H` stays `other` and is not retitled | `GER-KSS-000H`, `GER-KSW-000H` |
| ZH 1 (ex-Dutch destroyer) | `GER-DD-ZH001` under the approved `GER-DD-Z<nnn>` family (H2) | `GER-DD-ZH001` |
| U-boat numbers | `GER-SS-U<number as written>` (H2; no extra zeros; four digits when the boat has them) | `GER-SS-U212`, `GER-SS-U1191` |
| Named 1920s torpedo boats | `GER-TB-<NAME>` in ASCII, umlaut as OE (H2) | `GER-TB-MOEWE`, `GER-TB-JAGUAR` |
| Numbered destroyers and T-boats | `GER-DD-Z023`, `GER-TB-T028` (three digits; already approved family) | `GER-DD-Z024`, `GER-TB-T024` |

Ships already published under the Western Front pilot keep those patterns (`US-DD-<hull>`, `US-CA-031` USS Augusta, `US-BB-033`, `UK-CL-<NAME>`, `GER-DD-Z<nnn>`, flotilla `GER-TBF-<nnn>`; `docs/air_naval_pilot.md` 8.1). Those ids are never renamed. **New US warship ids** take the `US-NAV-` prefix (`US-NAV-<ship_type>-<hull>`, for example `US-NAV-CA-036`) so a heavy cruiser cannot collide with a coast-artillery regiment (`US-CA-214` is already the 214th Coast Artillery, domain `ground`). See the Pacific air and naval patterns below. Where a source gives a ship's class differently from the ship's own class page, the class page decides and the other source is recorded as a conflict in the unit note.

**Pacific air and naval ids (Guadalcanal air/naval pilot, 26 November 2026, branch `guadalcanal-air-pilot`).** These are additions, not a renaming of any existing id. Scott approved the conventions on 26 November 2026. Domain `air` for flying units and air commands (including a Japanese air fleet); domain `naval` for ships and naval commands. Shore-based aviation uses a base claim (`location_represents=base`). A mission is not a location claim; it lives in `data/missions/` and needs a base in force that day: either a shore `location_represents=base` claim (the latest non-alternate claim on or before the mission date), or an embarked-carrier relation (option b, approved 26 November 2026). **Embarked carrier air (option b).** Do not copy a carrier's sea coordinates onto the air group or its squadrons. Link the air group to the carrier, and each squadron to its air group, in `data/command_relations.csv` (`assigned` or `organic` as the source language supports; `attached` only when the source shows a temporary tasking). A mission for an embarked air unit is valid when that unit (or its air-group parent) has a preferred subordination in force on the mission date to a carrier (`domain=naval`, `ship_type` `CV`, `CVL` or `CVE`) that itself has a non-alternate location claim on or before that date. An active embarked air unit may have no claim file. When a squadron (or a flight echelon) actually operates from a land airfield, give it ordinary `location_represents=base` claims at that field, only on dates official sources date the detachment. Evidence for the group-to-carrier and squadron-to-group relations may sit on the carrier's claim: list the air units in `composing_units` and use `listed_by_higher_unit` (for a squadron-to-group row the ship's claim is accepted as the higher-unit listing when the group itself is in a preferred relation to that carrier on the claim date). "Cactus Air Force" is a composite of the units on Guadalcanal, not a unit id (the same rule as the CAM Division on the ground). Destroyers in the later naval pass are named battle participants and DesRon commands only, not a full Tokyo Express log. A numbered US Task Force uses echelon `task_force` (rank 14) and may be `active` with dated claims when a source places the force at a place; a Task Group uses `task_group` (rank 13) and may sit under a Task Force. The older wording that a task organisation is always a placeholder with no claims applied to the Western Front convention and is no longer a hard rule.

| Unit | Pattern | Example |
|---|---|---|
| US Task Force | `US-TF-<nnn>` (echelon `task_force`; new Pacific use). The Western Front pass stored some numbered task *forces* as `US-TG-<n>` with echelon `task_group`; those ids and that echelon stay until a later pass | `US-TF-061` (Task Force 61) |
| US Task Group | `US-TG-<nnn>` (echelon `task_group`; existing pattern, now used for groups only on new rows). A Task Group may sit under a Task Force | `US-TG-0674` (Task Group 67.4); `US-TG-0621` is the form if a source names TG 62.1; do not invent a group number |
| US Marine Aircraft Wing | `US-MAW-<nnn>` (`air_wing`, branch `Marines`) | `US-MAW-001` (1st Marine Aircraft Wing) |
| US Marine Aircraft Group | `US-MAG-<nnn>` (`air_group`, branch `Marines`) | `US-MAG-023` (MAG-23) |
| US Marine fighter, scout-bomber, observation, bomber, or utility squadron | `US-VMF-<nnn>`, `US-VMSB-<nnn>`, `US-VMO-<nnn>`, `US-VMB-<nnn>`, `US-VMJ-<nnn>` (`air_squadron`, branch `Marines`) | `US-VMF-223`, `US-VMSB-232`, `US-VMO-251` |
| US Army Air Forces units | existing `US-AF-<nnn>`, `US-FG-<nnn>`, `US-FS-<nnn>`, `US-BG-<nnn>`, `US-BS-<nnn>` | `US-AF-013` (Thirteenth Air Force), `US-FS-067` (67th Fighter Squadron), `US-BG-011` (11th Bombardment Group). Do not reuse `US-FW-067` (already the 67th Fighter Wing, Western Front) |
| New US warship | `US-NAV-<ship_type>-<hull>` (`naval_unit`) | `US-NAV-CA-036`, `US-NAV-CV-006`. Existing `US-BB-033`, `US-CA-031`, `US-DD-<hull>` stay |
| Japanese fleet or air fleet | `JPN-FLT-<nnn>` | `JPN-FLT-008` (8th Fleet, domain `naval`, echelon `fleet`); `JPN-FLT-011` (11th Air Fleet, domain `air`, echelon `air_force`). Naval echelons still require domain `naval`, so an air fleet cannot use echelon `fleet` |
| Japanese air flotilla (Kōkū Sentai) | `JPN-AIRFLOT-<nnn>` (`air_division`, domain `air`). Documented as the rung between `JPN-FLT-` and `JPN-KOKUTAI-` | `JPN-AIRFLOT-025` (25th Air Flotilla) |
| Japanese kōkūtai (air group) | `JPN-KOKUTAI-<nnn>` or `JPN-KOKUTAI-<NAME>` for a named group (`air_group`, domain `air`) | `JPN-KOKUTAI-002`, `JPN-KOKUTAI-TAINAN` |
| Japanese destroyer squadron | `JPN-DESRON-<nnn>` (`naval_squadron`, domain `naval`) | `JPN-DESRON-002` |
| Japanese carrier, cruiser or battleship division (new Pacific use) | `JPN-CARDIV-<nnn>`, `JPN-CRUDIV-<nnn>`, `JPN-BATDIV-<nnn>` (`naval_division`, domain `naval`) | `JPN-CARDIV-001`, `JPN-CRUDIV-006`, `JPN-BATDIV-011` |
| Japanese named warship | `JPN-<ship_type>-<NAME>` in ASCII (`naval_unit`) | `JPN-BB-HIEI`, `JPN-CV-SHOKAKU`, `JPN-CA-CHOKAI` |
| Australian warship (new) | `AUS-<ship_type>-<NAME>` in ASCII (`naval_unit`), same nation-prefix-plus-type-plus-name pattern as `UK-CA-FROBISHER` and `UK-CL-AJAX` | `AUS-CA-AUSTRALIA`, `AUS-CA-CANBERRA`, `AUS-CL-HOBART` |
| US destroyer squadron (new Pacific use) | `US-DESRON-<nnn>` (`naval_squadron`, domain `naval`) | `US-DESRON-004` (Destroyer Squadron 4) |

Contributor traps from the same passes, written out for authors in [CONTRIBUTING.md](../CONTRIBUTING.md) (Pacific worked example): leave `scope` blank in `data/units.csv` (blank means in-scope; do not write `in_scope`); `units.csv` `parent_unit_id` is organic only; every claim URL must already be in `references_meta.csv` exactly, including a trailing slash; do not repeat the same `R###` in one `source_locator`; keep claim files sorted by date then `claim_id`; a named commander needs a person, tenure and commander-claim link (`unknown` is allowed; tenure role is `commander` or `embarked_commander`, not `commanding_officer`); a command relation needs a CRC row; an `active` unit needs a claim file; ONI / Cressman / DANFS are one family; CombinedFleet is a finding aid, not a 0.7 family; `sea_position` stays at 0.5; a claim's `sub_theater` must match its operation; `location_basis` has no `source_text`; `precision_km` is only 1, 3, 5, 10, 25 or 50; mission types have no `interception` (use `fighter_sweep`) and target categories have no `warship` or `transport_shipping` (use `port_or_shipping`). A JACAR parent catalog title can misdescribe a child item.




## Free-text conventions

- `composing_units`: unit ids, listed when first given or when they change; blank (and `composing_text` blank) means unchanged from that unit's previous row; `unknown` means no data. Items are separated by `; `. `composing_text` holds what is not a unit of the table, with the qualifier form `<unit_id> (<qualifier>)` for a listed unit (`GER-PZ-002D (elements)`).
- `engaged_with`: enemy unit ids separated by `; ` (for example `GER-INF-352D; GER-INF-716D`). Blank = no combat that day; `unknown` = combat with no opponent identified. `engaged_note` holds an opponent that is not a unit, as written.
- `commander`: rank and name as given by the sources; command changes are written like `X (killed 12 June); Y from that evening`.
- `source`: URLs separated by ` | `. The coordinate source is not in it: it is on the place (`coord_reference_id`, `coord_source_note`) or, for a claim with its own point, in `coord_override`.
- `location_qualifier`: what is specific to the claim about the place, in the sources' words (`division HQ Le Molay-Littry`, `point = Cheux`); the first token `vicinity` means the claim says "vicinity of" the place.
- `operation_id`: one value. A row that two operations both claim (an operation and the operation it supported) takes the more specific or the larger one and the other is linked in `data/operation_relations.csv`.
- `current_activity`: short lower-case phrase (about 120 characters at most), no trailing period; free text, not a vocabulary. Describe the one action the sources document on that date at that place, in the sources' own terms (who did what, where). Do not state a direction, aim or result the sources do not give (for example "attacking from the bridgehead" when the source says the attack was postponed or contained), and do not join several actions with `;`: use `notes` for the rest. `scripts/validate.py` warns on long or hedged activities.

## People and unit commanders (`data/people.csv`, `data/unit_commanders.csv`, `data/unit_commander_claims.csv`)

Approved 23 November 2026 (CM1-CM13), Phase 1 of the v1.0 public-release plan. Claim `commander` cells stay as required source-stated text, including `unknown`, and are not rewritten (CM2). The tables record people and dated tenures derived from those cells.

- **`data/people.csv` (`PE0001`+).** One row per person: `person_id`, `canonical_name`, `sort_name`, `given_names`, `surname`, `name_particles`, `generation`, `alt_names` (other sourced spellings, `;`-separated), `nationality` (optional; a `nationalities.csv` `name` when clear), `name_completeness` (`full`, `surname_only`, `incomplete`), `notes`. No birth or death dates in Phase 1 (CM11).
- **`data/unit_commanders.csv` (`UC0001`+).** One dated tenure of one person in one role on one unit, with the same interval columns as `command_relations.csv` (`valid_from` / `valid_to`, `valid_from_latest`, `valid_to_earliest`, times, `relation_start_basis` / `relation_end_basis` / `relationship_date_basis`, `end_unknown`, `change_undated`), plus `role` (`commander_role`), `rank` (free text as stated), `rank_disputed`, `status` (`claim_status`), `conflict_group_id` (`G###`, required when status is `alternate` or `disputed`), `reference_ids`, `note`, and optional `source_locator` (added 28 December 2026). A tenure needs evidence: either at least one linked claim in `data/unit_commander_claims.csv`, or a non-blank `source_locator` naming at least one reference in `reference_ids`. A tenure evidenced only by `source_locator` is treated as observation-only in overlap checks.
- **Date rule (CM3).** A name on date X without appointment or relief language means the person is known to have been in command on X (`valid_from_basis` = `claim_date`). It is not a take-command date. Do not invent an end from the next officer's first sighting: if a later preferred `commander` tenure starts and the earlier one is still open, close the earlier one with `valid_to_earliest` = last observation, `valid_to` = the day before the next start (or the same day for a same-day handover), `valid_to_basis` = `inferred_from_next_claim`, `end_unknown` = `true`, and `change_undated` = `true`. `valid_to` is blank if and only if `valid_to_basis` is `open_at_last_claim`.
- **`data/unit_commander_claims.csv`.** `tenure_id`, `claim_id`, `role` (`asserts_start`, `asserts_end`, `observed_during`), `stated_note`. A named (non-`unknown`) claim must be linked to at least one tenure. An `unknown` claim may be linked only as `asserts_end` (a sourced vacancy, C0862). When one claim names more than one person (a semicolon handover, or embarked officers on a ship), each person has a link; build files join the distinct `person_id`s with `;` in id order (`commander_person_id`).
- **Roles (CM5).** `commander`, `acting_commander`, `temporary_commander`, `deputy_commander`, `embarked_commander`. Royal Navy `Act.` / `Ty. Act.` is acting *rank*, not `acting_commander`. `acting_commander` and `temporary_commander` may overlap a still-in-post `commander`. `deputy_commander` and `embarked_commander` are not exclusive slots.
- **Build (CM12, CM13).** `build/people.csv` and `build/unit_commanders.csv` are unified across all domains (with a `domain` column) and include `preferred`, `alternate`, and `disputed` tenures so commander conflicts stay visible. `commander_person_id` is added to `build/all_claims.csv` and `build/all_claims.json`; both `commander` and `commander_person_id` appear on `build/claims.geojson`.

## Staff appointments, person activities and identity links (28 December 2026)

Added 28 December 2026 to record staff officers, non-command wartime acts, postwar writings (books and memoirs), and uncertain person matches without changing the meaning of claims or commander tenures. None of these tables feeds `build/all_claims.csv`, command relations, or the `who_controls` grid. `scripts/validate.py` checks them via `scripts/people_tables.py`, `scripts/check_other_ids.py` protects `SA` and `PA` ids and their conflict groups, and `scripts/build.py` copies them verbatim into `build/`.

- **`data/staff_appointments.csv` (`SA0001`+).** One row per person holding one staff post (`staff_role`, with optional `role_as_stated` and `rank`) on one unit over one interval. Uses the same interval columns and date rules as `unit_commanders.csv`. Evidenced directly by `reference_ids` and required `source_locator`. Deputy commanders stay in `unit_commanders.csv`, not here. Exclusive posts (`chief_of_staff`, `operations_officer`, `intelligence_officer`, `quartermaster`, `personnel_officer`, `adjutant`) cannot have overlapping preferred holders on the same unit except for same-day handovers or a shared `conflict_group_id`.
- **`data/person_activities.csv` (`PA0001`+).** One row per dated act or event for one person (`activity_type` from `person_activity_type`, including postwar books and memoirs under `wrote_report`). Carries `date`, optional `date_latest`, `date_precision`, optional `time`, optional links (`unit_id`, `place_id`, `event_id`, `loss_id`), `rank`, `description`, `identity_confidence` (`certain`, `probable`, `possible`), `status`, `conflict_group_id`, `reference_ids`, required `source_locator`, optional `source_perspective`, and `note`.
- **`data/person_identity_links.csv`.** Pairs (`person_id_a`, `person_id_b`, lower id first) with `relation` (`same_person_probable`, `same_person_possible`, `not_same_person`), `reference_ids`, required `source_locator`, and `note`. Used to link uncertain matches without merging on a guess.
- **Entry threshold.** Add a person to `data/people.csv` when at least one holds: a named command or staff role, or a rank of field officer and above; the same person appears in two or more sources; or a notable act or event (decorated, killed or captured while named with a role, wrote a cited report or memoir, or otherwise a person of interest). Ordinary named soldiers remain in private page notes.
- **Sensitivity (pre-publication decision deferred).** Interrogation and intelligence reports name captured ordinary soldiers. Handling of ordinary soldiers' names (publish, initials, or omit from public release while keeping in private notes) is deferred until before public release.
- **Derived commander on the claim date (24 November 2026).** `build/all_claims.csv`, `build/all_claims.json` and `build/claims.geojson` also carry `commander_on_date`, `commander_on_date_person_id`, `commander_on_date_source` (`claim` or `tenure`) and `commander_on_date_basis` (`stated`, `narrative`, `inferred_start`, `inferred_end`, `inferred_start_end`). These are build-only columns: `data/claims/` is not edited and the source-stated `commander` field is unchanged. `source=claim` when the claim names a commander. A sourced vacancy (`commander=unknown` and the claim's links are only `asserts_end`, as with C0862) stays blank. Otherwise a preferred tenure of the same unit that covers the claim date (inclusive `valid_from`..`valid_to`, or open if `valid_to` is blank) is used. Only day-level (`YYYY-MM-DD`) claim dates are matched. Alternate and disputed tenures are ignored. If several preferred tenures cover the date, all are listed, ordered by role (`commander`, `acting_commander`, `temporary_commander`, `deputy_commander`, `embarked_commander`), then `person_id`, then `tenure_id`, with each person once. `valid_from_basis` `claim_date` or `inferred` is an inferred start; `valid_to_basis` `inferred_from_next_claim` or `inferred` is an inferred end; `open_at_last_claim` is not treated as inferred. Vocabularies: `commander_on_date_source`, `commander_on_date_basis`.

## Command relations

Command is not stored in the claim files. It is a table of intervals, with the claims as evidence:

- **`data/command_relations.csv`** (master, one row per relation, ids `CR0001`...): one interval of one relationship between a subordinate unit and a higher unit. Columns: `relation_id`; `subject_unit_id`; `higher_unit_id` (blank only for an explicit `unknown` placeholder, with a `note` saying what is unknown); `relationship` (vocabulary below); `valid_from` / `valid_to` (first and last day, inclusive; blank `valid_to` = no end recorded), with `valid_from_latest` and `valid_to_earliest` when only a range is known, optional `valid_from_time` / `valid_to_time` (`HH:MM`); `valid_from_basis` (vocabulary `relation_start_basis`: a sourced basis, or `claim_date` when nothing dates the start and `valid_from` is the first claim that lists the relation); `valid_to_basis` (vocabulary `relation_end_basis`: a sourced basis, `inferred_from_next_claim`, or `open_at_last_claim`); `end_unknown`; `change_undated`; `date_basis` (where the evidence comes from; feeds the `support` column of the derived table); `ordered_date` (the day the order was issued, never after `valid_from`); `status` (`preferred`, or `alternate` / `disputed` for a relation known only from competing claims); `note`. The natural key (`subject_unit_id`, `higher_unit_id`, `relationship`, `valid_from`, `valid_to`, `status`) is unique, and one (subject, higher, relationship) can have several intervals (it ended and came back).
- **`data/command_relation_claims.csv`** (evidence, one row per claim-relation link): `relation_id`, `claim_id`, `seq` (position in the claim's list), `role` (`asserts_start`, `asserts_end`, `asserts_start_and_end`, `observed_during`: what a claim of the subject unit says about the dates, which must agree with the stated columns; `listed_by_higher_unit`: the claim belongs to the HIGHER unit and lists the subject as a component, so it is evidence for the relation but not one of its own relationships, see below) and the `stated_*` columns, which keep exactly what the claim itself stated for that relation (`stated_effective_from`, `stated_effective_from_latest`, `stated_effective_time`, `stated_ordered_date`, `stated_effective_to`, `stated_effective_to_earliest`, `stated_effective_to_time`, `stated_effective_to_basis`, `stated_date_basis`, `stated_note`). The master interval is the merge of what its claims stated; the `stated_*` columns are the audit trail. A link of role `listed_by_higher_unit` (the claim is the higher unit's, for example a corps claim whose `composing_units` names a division attached to it) needs a `stated_note` (what the claim said about the unit), states a date only if the claim gave one, does not appear in the listing claim's rebuilt `command_relationships`, takes the next `seq` after the claim's own relations, and requires the subject to be listed in the claim's `composing_units`; a relation whose subject has no claim of its own (a placeholder unit) is evidenced this way. Relationships whose subordinate formation is not a unit of the table at all are kept in [`docs/deferred_relations.md`](../docs/deferred_relations.md). References stay with the claim (`reference_ids`, `data/claim_reference_roles.csv` role `command_relationship`).
- **`data/command_relation_overlaps.csv`**: every contradictory overlap, documented. Two preferred relations of one subject contradict each other when they have the same relationship class (`assigned` and `unspecified_subordination` count as one class), different higher units of the same echelon and overlapping intervals. Such an overlap is accepted only if listed here (`kind`: `transfer_dates_differ` or `concurrent_by_source`, with an explanation); an unlisted or stale entry is a validator error. Concurrency across echelons (a division assigned to an army and attached to a corps) is by design and not an overlap. Nothing is resolved here: the two intervals stay as the sources give them.

**`data/who_controls_overrides.csv`** (14 November 2026, Scott decision): per-relation exceptions to the `who_controls.py` precedence. Columns `relation_id` (primary key; a preferred, non-organic relation whose subject has a preferred organic relation), `effect` (vocabulary `who_controls_override_effect`; one value, `defer_to_organic_parent`: the lookup does not use this relation when it answers for its subject, so the organic fallback applies), `decided_by`, `decided_on`, `old_value`, `new_value`, `reason`. The relation itself is not edited or deleted; it stays in `data/command_relations.csv` and `build/command_relations.csv`, and its note carries a `Review:` annotation. Rows are sorted by `relation_id`. Today: `CR0017` and `CR0026`. `build/who_controls_overrides.csv` is a verbatim copy that `who_controls.py` reads; a set-aside relation that covers the date is printed as a `note:`. It is a per-unit decision list, not a general rule: add a row only on a decision by Scott.

**`build/organic_relations.csv`** (14 November 2026) is the opposite selection of the same derivation: only the preferred `organic` relations, all domains, the same columns (including `last_listed_date`). `scripts/who_controls.py` reads it for the organic fallback and nothing else does; `build/command_relations.csv` still excludes `organic`.

**`build/command_relations.csv`** is derived from the master table (preferred relations except `organic`): it adds `subject_name`, `higher_name`, `support` (`documented`, `table` or `inferred`), `source_claim_ids` (the preferred claims that list the relation, oldest first) and `last_listed_date` (the date of the latest of those claims; the last observation, see "Reading a command interval"). `python scripts/build.py --check` fails if the file differs from what the tables give.

A claim's **list of relationships is rebuilt** from these tables: `common.load_all_claims()` (and the validator and the audits) add the former `command_relationships` text to every claim, and `build/all_claims.csv` carries it as a derived column after `parent_unit_id` (compact JSON list of `{"unit_id", "relationship", effective_from, effective_from_latest, effective_time, ordered_date, effective_to, effective_to_earliest, effective_to_time, effective_to_basis, note, date_basis}` in that key order; `unit_id` null for a placeholder; blank when the claim lists no relation). It is not a column of the claim files. To record a claim's command situation: add the relations it lists to the master table (extend the interval of an existing relation, or add a new one), add one row per relation to `data/command_relation_claims.csv` with the `stated_*` values the claim gives, and set `parent_unit_id`; `scripts/validate.py` checks the links, roles, intervals and overlaps, and `python scripts/build.py` regenerates `build/`. `scripts/migrate_command_relations.py` (run once) moved the former JSON cells into the tables and can re-check the migration (`--verify REF`).

Flags: `end_unknown` is `true` for a relationship that is temporary by nature (anything but `organic`, `assigned`, `unspecified_subordination` and `unknown`: `attached`, `operational_control`, `administrative_control`, `reserve`, `supporting`, `coordinating`) whose end no source dates, so `valid_to` is only inferred from the unit's next claim or still open. A standing relationship without a sourced end is `false`: it ends when another one replaces it. `change_undated` is `true` on both relations of a parent change that no source dates (five German changes of June 1944); the change fell between `valid_to_earliest` of the outgoing relation and `valid_from` of the incoming one, and nothing is guessed inside that range.

`parent_unit_id` is the **operational parent on the row's date**: the formation the unit was attached to or operating under that day, otherwise its standing parent. It must also be the higher unit of one of the claim's relations. The **standing parent is recorded only as a relation**, `organic`, `assigned` or `unspecified_subordination`: when an `attached` or `operational_control` relation exists, `parent_unit_id` must be that relation's higher unit and the standing parent stays a relation of the claim (an independent brigade attached to a division for an assault is `attached` to the division and `assigned` to the army or corps that holds it). If the standing parent is not known, say so with a relation of relationship `unknown` (no higher unit, a note). A separate, independent or ad-hoc unit with no standing organic parent (`independent=true` in `data/units.csv`) may have only an `attached` or `operational_control` relation; the validator does not warn that those claims lack a standing-parent entry. A claim never lists a relation that only started on a later date: `valid_from` (and `stated_effective_from`) says when it began and the claim date decides what applies. For a battle group, the `parent_unit_id` in `data/units.csv` must be a relation of every claim as `organic`. Add a formation to `data/units.csv` (as a placeholder unit if it has no claims) rather than leaving `higher_unit_id` blank: the validator rejects a blank higher unit for any relationship except `unknown`.

How to choose the value (the full definitions are in the table below):

- `organic` is only for a constituted component: a regiment or battle group of its own division, a battalion of its own regiment. A division, corps or army under a higher headquarters is never `organic`; the validator warns when it is.
- `assigned` when the source says assigned, or names the unit as a standing member of the headquarters' order of battle without attachment language. Army to army group and corps to army links from narrative histories are normally `assigned`.
- `attached` only where the source says attached or shows a temporary tasking.
- `unspecified_subordination` when the source shows the subordination but does not distinguish assigned from attached, for example the CMH ETO-OB assignment tables' single corps column (the army and army-group columns are separate and are recorded as assigned or attached). Never convert it to `assigned` or `attached` without a source.
- `operational_control`, `administrative_control`, `supporting` and `coordinating` describe a different kind of authority and can sit beside a standing entry (for example SHAEF with operational control over 6th Army Group on 15 September 1944; 21st Army Group coordinating 12th Army Group until 31 August 1944). A retained theater or territorial function is not an `administrative_control` link: AFHQ kept supply, administration and civil affairs "in the area overrun" on 15 September 1944, which the source does not state as control of the army group or of Seventh Army, so AFHQ is listed as `unknown` with a scoped note.
- Entries written before 25 October 2026 used `organic` for every standing parent; they were converted by the Batch 1 review ([`docs/review/review_changes.md`](../docs/review/review_changes.md), "Systemic changes"): table-derived links became `unspecified_subordination`, other formation-to-higher-HQ links became `assigned`.

A claim lists one relation per higher headquarters. When the kind of authority changes during the claim's period (for example 21st Army Group's coordination ending on 31 August), give the relation a `valid_to` and say so in its `note`; put the change history in the claim's `notes`.

### Validity of a relationship

A claim's list of relations is a statement about one dated claim row, not a standing fact; the master interval says how long the relation held. `valid_from` and `valid_to` bound it when a source gives them. **A missing end never means the relationship held indefinitely**: it means no source records one. Wherever a source dates an end, give it, especially for `attached` and `operational_control` (temporary by definition). Where none does, the master table closes the interval on the day before the unit's next claim that no longer lists the relation (`valid_to_basis` = `inferred_from_next_claim`, with `valid_to_earliest` the last claim that lists it) and sets `end_unknown` to `true`; a relation still listed by the unit's latest claim stays open (`open_at_last_claim`). The validator prints a count of the claim entries behind such inferred ends, and `scripts/audit_command_location.py` lists their claim ids. `build/command_relations.csv` (derived by `scripts/build.py` from the master table: names, a `support` column and the evidence claim ids added; every preferred relation except `organic`, all nationalities and dates, explicit `unknown` placeholders included with a blank higher unit) is the table `scripts/who_controls.py` reads. Its `support` column says `documented` (narrative or order dates), `table` (CMH assignment table dates) or `inferred`. The claims stay the evidence; the master table is an interpretation of them and the derived table is rebuilt, never edited. `python scripts/who_controls.py US-ARM-002D 1944-08-28` answers "who held this unit on this date" from it; where only an `unknown` placeholder covers the date it says no higher headquarters is recorded.

Order and effect can differ: the 35th Division was attached to V Corps by an order on the evening of 27 July and V Corps took control on 28 July; the relation keeps both (`ordered_date` 27 July, `valid_from` 28 July). Where a table date and a narrative date differ, the relation keeps the one it states in `date_basis` and the other goes in the `note`.


### Reading a command interval

A relation says that a subject unit stood in a relationship to a higher unit from `valid_from` to `valid_to`. Not every day of that interval is evidenced: the claims that list the relation are observations (`data/command_relation_claims.csv`), and the interval joins them. The columns separate what a source says from what the table infers:

| what a reader wants to know | where it is |
|---|---|
| Is the start sourced? | `valid_from_basis`: `order`, `assignment_table` or `narrative` are sourced; `claim_date` means no source dates the start and `valid_from` is the first claim that lists the relation; `inferred` is an inference |
| Is the end sourced? | `valid_to_basis`: `order`, `assignment_table` or `narrative` are sourced; `inferred_from_next_claim` (the day before the unit's next claim that no longer lists the relation) and `open_at_last_claim` (still listed by the unit's latest claim, blank `valid_to`) are not |
| The earliest and the latest plausible transition | `valid_from_latest` (start between `valid_from` and this date) and `valid_to_earliest` (end between this date and `valid_to`); both blank when a single date is given |
| The last date on which a claim lists the relation (the last observation) | `last_listed_date` in `build/command_relations.csv` (derived, not a master-table column): the date of the latest preferred claim that lists the relation; for an inferred end it equals `valid_to_earliest` |
| The date through which the relationship is evidenced | `last_listed_date`; after it the relationship is a carry-forward, not an observation |
| Is a temporary relationship's end unknown? | `end_unknown` true (kinds that are temporary by nature, see "Flags") |
| Is a parent change undated? | `change_undated` true (both relations of the change) |
| How good is the evidence overall? | `support` in `build/command_relations.csv`: `documented` (narrative or order dates), `table` (CMH assignment-table dates) or `inferred` |

**How the end counts relate.** On 26 October 2026 the master table has 379 relations (375 on `main`, plus five added and one removed on branch `open-items-oct26`: CR0376 to CR0380 added, the placeholder CR0037 removed). By end basis: 200 `open_at_last_claim`, 137 `inferred_from_next_claim`, 30 `assignment_table`, 11 `narrative`, 1 `inferred` (CR0036). `end_unknown` is true on 54 of them: 17 of the 200 open ends and 37 of the 137 inferred-from-next-claim ends. The two sets measure different things:

- A **temporary** relationship (`attached`, `operational_control`, `administrative_control`, `reserve`, `supporting`, `coordinating`) normally has an end, so a missing sourced end is a real gap: `end_unknown` is true. These are the 54 (open 17, inferred 37).
- A **standing** relationship (`assigned`, `unspecified_subordination`, `unknown`, `organic`) has no expected end: it lasts until another standing relationship replaces it, so a missing end is not a gap and `end_unknown` is false. These are the other 283 open or inferred-from-next-claim ends (open 183, inferred 100).
- For both, `open_at_last_claim` and `inferred_from_next_claim` say how long the *evidence* reaches, not how long the relationship lasted. A standing relationship that is open at its last claim is read as "no replacement recorded", not as "confirmed through the end of the data".
- The 114 starts with basis `claim_date` have the same limit on the other side: the relationship may have begun earlier.

**The staleness rule (`scripts/who_controls.py`).** A relationship is read as certain only up to its `last_listed_date`. For a date *after* the last listing of a relationship whose end basis is `open_at_last_claim`, the answer is `possible` for at most `OPEN_CARRY_FORWARD_DAYS` (90) days after that listing, and the reason says when it was last listed and how many days earlier. A standing relationship is carried forward until a replacement is recorded, so the answer says "carried forward"; a temporary one has no recorded end. Beyond 90 days the interval no longer covers the date: the unit is not answered as `possible` at that parent (the answer is dropped, not a new 'stale' or `UNKNOWN` state). This is a reading cutoff, not an invented fact about how long the assignment lasted; the tables keep `open_at_last_claim` and no end date is written. 90 days is the same threshold already used to flag stale-relation repair candidates (methodology, 9 November 2026). 60 days was considered and rejected: on VE-Day it would also drop late-war divisions last listed only 61-89 days earlier (for example the 11th Panzer Division, last listed 8 March, still in action in early May). 90 days still removes the leftover that the de Jong pass noted: 101 German units answering on VE-Day off listings 90+ days old, including June 1944 Kampfgruppen, plus named cases such as the Stoottroepen (`NL-INF-STOOT`, last listed 18 September 1944; a 14 November 2026 source pass did not find a later formation-level Allied parent). The 79th Armoured Division (`UK-ARM-079D`) was the other named leftover; its listing was later refreshed to 12 April 1945 (scenario 262). This is the rule that already applied to an end inferred from the next claim (a date after `valid_to_earliest` is `possible` within its bounded interval). Every interval without a sourced end also prints a label with its `last_listed_date` and end basis, whatever its status; an interval with a sourced end (order, assignment table, narrative) is not capped. A later relation that still covers the date continues to answer, so a unit is not dropped merely because one stale interval is cut off. Allied relations still in force on 8 May 1945 stay `open_at_last_claim` in the tables; the cutoff does not invent an end row for them. In the reader's terms: `certain` is observed on that date or between two observations; `possible` is carried forward from the last listing (for at most 90 days), or an inferred or undated boundary, or a documented overlap of two transfer dates; `UNKNOWN` is a level at which the sources give two candidates and none is observed on the date (or the hour of the change is undocumented). The operational chain applies the same rule at each level, so a chain built on a stale relationship is `possible` at that level and above it.

**The organic fallback (`scripts/who_controls.py`, 14 November 2026).** `organic` relations are not in `build/command_relations.csv`, so a unit whose only relation on a date was organic (a combat command, a Kampfgruppe, a regiment of its own division) used to have no operational answer. Now, at any level of the chain where no non-organic relation of any kind covers the date (operational_control, attached, assigned, unspecified_subordination, reserve, administrative_control, unknown with a named higher unit, ...), the lookup falls back to the unit's organic parent, read from `build/organic_relations.csv`, and goes on up the chain from that parent as normal (the parent may fall back too). An explicit non-organic relation always wins, even a `possible` one that is stale but still inside the 90 days. The organic relation follows the same staleness rule as every other interval (`certain` up to its `last_listed_date`, `possible` for at most `OPEN_CARRY_FORWARD_DAYS` after that, then dropped). A fallback answer is marked: the interval line ends `[organic_fallback: no operational, attachment or other non-organic relation covers this date]` and the chain level reads `(organic_fallback, certain|possible)` in place of the relationship, so it cannot be mistaken for a sourced operational link. An explicit `unknown` placeholder with no higher unit does not block the fallback and is printed as a `note:` line. The fallback adds no data and no relation: the organic relation is the sourced fact; only the lookup rule changed.

A hypothetical example: a corps listed as assigned to an army by the unit's claims of 1 October and 20 October, and not by the next one: the relation is evidenced on 1 and 20 October, and everything between them is carried by the interval; the end is the day before the next claim and is an inference (`inferred_from_next_claim`, `valid_to_earliest` 20 October).

### Same-unit splits

A subject unit can have two relations to the same higher unit that touch or overlap in time. This is not a change of parent and not a contradiction; it happens in two ways:

- **One corps, two wordings.** The CMH assignment tables have one corps column, so a corps link from the table is `unspecified_subordination`, while a narrative or an earlier claim may call the same link `assigned`. Where both are stored, the rows share the subject and the higher unit and differ only in the relationship word and the dates their evidence supports. On 26 October 2026 there are 8 such pairs: CR0083/CR0084, CR0091/CR0092, CR0103/CR0104, CR0206/CR0209, CR0218/CR0220, CR0236/CR0237, CR0251/CR0254 and CR0344/CR0345.
- **A placeholder in the middle.** When a claim lists the parent as unknown (a placeholder relation with no higher unit) between two intervals of the same higher unit, the first interval ends the day before the placeholder (`inferred_from_next_claim`), which is a date the evidence reaches and not a date a source gives. On 26 October 2026 this happens once: CR0041, CR0042 and CR0043 (Panzer Lehr and I SS Panzer Corps, 13 to 26 June 1944). There are 22 placeholder relations in all; the other 21 do not have the same higher unit on both sides.

**How to read them.** Treat the rows of a split as one continuous interval from the earliest start to the latest end of the rows (each pair note states it); the corps did not change. A same-unit split is never a contradictory overlap (the higher unit is the same), so `data/command_relation_overlaps.csv` has no row for it and the validator does not ask for one. `who_controls` names the same corps for every date of such a pair; where the two rows overlap it prints both lines. No rows were merged and the split itself changed no date: each row keeps the wording and the evidence of its own source (CR0209 and CR0254 later moved to the start the CMH table gives, see "Start of a table-based interval" below, and the pair note of CR0206 and CR0209 states the interval that results). The `note` of every relation in a pair contains a sentence that starts "Same-unit split:"; the note of CR0041 contains one that starts "Placeholder end" and the placeholder CR0042 keeps its own note, because `who_controls` prints a placeholder's note in its answer. Merging the pairs, or ending the earlier row where the later one ends, is a possible later change and needs a decision (docs/review/verification_results.md, "Decisions pending", item 2).

### Start of a table-based interval (`valid_from_basis` `assignment_table`)

**Convention.** When `valid_from_basis` is `assignment_table`, `valid_from` is the date of the CMH ETO-OB assignment-table row in which the entry began: the first row of the unbroken run of rows that list the higher unit in the column that matches the relationship (corps column for a corps link, Army or Army Group Assigned or Attached for an army or army-group link). It is not the date of the first claim that lists the relation. The table is the source of the date; a claim only carries the table row it cites, and the link row of that claim states the table date in `stated_effective_from`, while the claim keeps its own date.

**Consequence for `who_controls` and for any reader.** A relation can therefore start before the first claim of its unit (or before the first claim that lists it). For the days in between the dataset has no claim for the unit, only the table, and `who_controls` reports the relation for those days with the certainty of a table date. This is intended: the table says the unit stood under that headquarters from that row, and leaving the start at the first claim would say that the relation began on the day the dataset first observed it, which is not what the basis `assignment_table` claims. Each relation moved this way says so in its `note` (the old and the new start, the table row, the unit's first claim, and the days that rest on the table alone). Such an interval can be long (up to 284 days in the full set of candidates); the table records an assignment, not the presence of the unit in a theatre or at a place.

**Where it applies on 26 October 2026 (decision V-013, Scott, 26 October 2026: option C, first for the firm cases only).** Applied first to 8 relations: CR0162 (10th Armored Division to Third Army, 23 October to 10 October 1944), CR0164 (to First Army, attached, 17 to 16 December), CR0209 (2nd Infantry Division to V Corps, 1 August to 14 April), CR0223 (5th Infantry Division to XV Corps, 31 January 1944 to 24 December 1943), CR0254 (29th Infantry Division to XIX Corps, 1 August to 14 June), CR0292 (45th Infantry Division to Seventh Army, administrative control, 13 to 1 July), CR0313 (80th Infantry Division to XII Corps, 1 August to 11 June) and CR0353 (94th Infantry Division to XIII Corps, 28 August to 27 July 1944). Batch (a), decided by Scott the same day, applied the convention to the 7 army and army-group relations of the same units: CR0161 (10th Armored Division to 12th Army Group, 23 October to 5 September 1944), CR0208 (2nd Infantry Division to First Army, 1 August to 14 April), CR0227 (5th Infantry Division to 12th Army Group, 4 to 1 August), CR0228 (to Third Army, 4 to 1 August), CR0253 (29th Infantry Division to First Army, 1 August 1944 to 22 October 1943), CR0312 (80th Infantry Division to Third Army, 1 August to 11 June) and CR0352 (94th Infantry Division to Ninth Army, 28 August to 11 July). CR0228 now overlaps CR0225 (First Army, assigned, ending on 3 August, an end inferred from the next claim) on 1 to 3 August; the table lists First Army as attached from 1 August; the overlap is a documented `transfer_dates_differ` row in `data/command_relation_overlaps.csv`, and CR0225 is unchanged. Batch (b), decided by Scott the same day, applied it to the 13 relations that started 1 to 7 days after their table row: CR0096 (82nd Airborne Division to First Army, attached, 18 to 17 December 1944), CR0144 (5th Armored Division to First Army, 29 to 26 August), CR0235 (9th Infantry Division to First Army, 25 November to 20 November 1943), CR0278 (35th Infantry Division to 12th Army Group, 6 to 1 August), CR0288 (44th Infantry Division to 12th Army Group, 5 September to 30 August), CR0305 (79th Infantry Division to 12th Army Group, 3 to 1 August), CR0307 (79th Infantry Division to First Army, 29 to 26 August), CR0325 (83rd Infantry Division to 12th Army Group, 3 to 1 August), CR0326 (83rd Infantry Division to Ninth Army, 10 to 5 September), CR0332 and CR0333 (84th Infantry Division to 12th Army Group and to Ninth Army, 11 to 4 November), CR0360 and CR0361 (103rd Infantry Division to 6th Army Group and to Seventh Army, 6 to 1 November). Three of them overlap the earlier army of the same unit for the days between the table row and the end of that relation (CR0144 with CR0140, 26 to 28 August; CR0307 with CR0301, 26 to 28 August; CR0326 with CR0322, 5 to 9 September); each is a documented `transfer_dates_differ` row in `data/command_relation_overlaps.csv`, and the earlier relation is unchanged. Batch (c), decided by Scott the same day, applied it to the 17 relations that started 8 or more days after their table row: CR0203 (1st Infantry Division to First Army, 15 July 1944 to 1 November 1943), CR0120 (2nd Armored Division to First Army, 18 July 1944 to 24 November 1943), CR0219 (4th Infantry Division to First Army, 19 July 1944 to 10 January 1944), CR0264 (30th Infantry Division to First Army, 15 July to 8 February 1944), CR0343 (90th Infantry Division to Third Army, 19 June to 5 March 1944), CR0322 (83rd Infantry Division to Third Army, 1 July to 4 April 1944), CR0342 (90th Infantry Division to First Army, attached, 19 June to 23 March 1944), CR0140 (5th Armored Division to Third Army, 17 June to 29 March 1944), CR0275 (35th Infantry Division to Third Army, 8 July to 26 April 1944), CR0303 (79th Infantry Division to First Army, attached, 1 July to 29 May 1944), CR0297 (75th Infantry Division to 12th Army Group, 22 to 9 December 1944), CR0214 (3rd Infantry Division to Seventh Army, attached, 13 to 1 July 1944), CR0240 (26th Infantry Division to Ninth Army, 5 September to 24 August 1944), CR0244 (28th Infantry Division to Third Army, 24 to 14 April 1944), CR0289 (44th Infantry Division to Ninth Army, 5 September to 26 August 1944), CR0339 (87th Infantry Division to Third Army, 4 December to 25 November 1944) and CR0239 (26th Infantry Division to 12th Army Group, 5 to 28 August 1944). CR0366 (104th Infantry Division to Ninth Army, `administrative_control`, from 15 October 1944) was left as it is: the "(Admin)" mark first appears in the table row of 15 October, so that row is where this relationship began; the earlier rows list Ninth Army without the mark, which is a different relationship. Five of the 17 start more than 100 days before their first claim (CR0203, CR0120, CR0219, CR0264, CR0343); the stretch before 6 June 1944 is the unit's pre-D-Day period in the European theater and rests on the table alone, and their notes say so. A start moved this way can change the operational chain that `who_controls` prints: an army link that now exists earlier can be chosen as the unit's chain in place of a corps link recorded from a narrative (US-INF-090D on 12 June 1944), and an army whose own parent is not yet recorded for those days ends the chain (US-INF-044D on 4 September 1944). After batch (c) every one of the 157 relations that could be compared started on its table row. Batch (d), decided by Scott on 26 October 2026, covers the other 57: CR0130 (3rd Armored Division to First Army, 15 July 1944 to 20 November 1943), CR0133 (4th Armored Division to Third Army, 20 April to 1 February 1944), CR0157 (7th Armored Division to Third Army, 10 to 5 August 1944), CR0213, CR0283 and CR0291 (3rd, 36th and 45th Infantry Divisions to Allied Force Headquarters, 13 July to 1 July 1944), CR0284 (36th Infantry Division to Seventh Army, attached, 13 July to 1 July 1944), and CR0357 and CR0358 (102nd Infantry Division to 12th Army Group and to Ninth Army, 7 November to 28 August 1944). CR0130 starts more than 100 days before its first claim and says so in its `note`. 44 of the 57 were already on their table row. Four are left as they are and are open items for Scott: CR0105 (101st Airborne Division to I Airborne Corps) and CR0200 and CR0201 (XXI Corps to 6th Army Group and Seventh Army), whose `assignment_table` basis does not match their source, and CR0156 (7th Armored Division to 12th Army Group), whose table row is printed out of order (docs/review/verification_results.md, item 1a). With these four excepted, every `assignment_table` relation now starts on its table row, so the basis `assignment_table` means the date the table entry began and the `note` of each of the 54 relations moved says what the earlier date was. Batches (c) and (d) created no new overlap; the four existing `transfer_dates_differ` explanations that quoted a moved start (CR0140/CR0144, CR0240/CR0242, CR0244/CR0246, CR0322/CR0326) now quote the new one. For a start that is moved to an AFHQ row (CR0213, CR0283, CR0291) `who_controls` now prints AFHQ as a second assigned line for 1 to 12 July 1944, and for the 45th Infantry Division it is the only operational chain on those days, because the Seventh Army link of that division is administrative control.

### Intervals are inclusive; sequences, handovers and the ordered / effective / exercised states

- **`valid_to` is the last day the relationship held (inclusive).** On the day one relationship ends and the next begins, both relations cover the day. Which of the two held at a given hour of that boundary day is unknown unless an hour is recorded: `valid_from_time` and `valid_to_time` (optional `HH:MM`, 24-hour; each needs its date; say in the `note` which clock the source uses; the claim's `stated_effective_time` and `stated_effective_to_time` say what the claim gave) carry it into `build/command_relations.csv`. `python scripts/who_controls.py US-ABN-101D 1944-12-20 12:00` reports UNKNOWN for a level where two headquarters meet on a boundary day and no hour is documented, rather than choosing. There is no `valid_until_exclusive` key: a second convention would make every end date ambiguous.
- **A table observation and an operational transfer are different rows.** A CMH assignment table that lists a unit under a headquarters from a date is a `subordinate_assignment` row (or an `effective_from` with `date_basis` `assignment_table` on a later row); the dated narrative transfer is a `command_change` row. The two are a sequence, not a conflict group, and the table row does not assert control by a headquarters the narrative has not yet reached (101st Airborne Division: CMH table 17 December, VIII Corps operational control from 18 December, VIII Corps to Third Army during 20 December). A conflict group is for two claims that cannot both hold.
- **The immediate operational parent is `parent_unit_id`; higher headquarters follow by hierarchy.** A division under a corps that passes from one army to another has the corps as `parent_unit_id` before and after; the army appears in the corps' own rows. Do not put the army on the division's row only because a table lists it.
- **A temporary attachment that overlaps a table date is modelled with a range.** The 84th Infantry Division was "temporarily attached" to the XVIII Airborne Corps from 20 December (Ardennes p426) while the CMH table lists VII Corps from the same day; the Green Book has the XVIII Airborne Corps still giving orders on 21 and 22 December and the VII Corps officially assuming its front at 1630 on 23 December (p433). The XVIII entry is `attached` with `effective_to` 23 December and `effective_to_earliest` 22 December; the VII Corps entry is `unspecified_subordination` with `effective_from` 20 December and `effective_from_latest` 23 December.
- **Where a location stands for a later or nearby place, say so.** A headquarters row whose coordinate is the nearest later command post (84th Division at Marche on 20 December, the command post being documented there on 21 December) keeps `nearest_later_command_post`; a headquarters place taken from a neighbouring unit's command post is `inferred` (XVIII Airborne Corps, 19 December). A place that is the last listed one rather than the position on the date (Ninth Army at Maastricht, 20 December) is `nearest_earlier_command_post` and the note says "last-known".
- **Ordered, effective and exercised.** Four states can have different dates: *intended* (a plan or tentative selection), *ordered* (an order or alert is given), *effective* (the order takes effect) and *exercised* (the headquarters is shown commanding). The model today keeps them cheaply: `ordered_date` is the order, `effective_from` (with `effective_time`) is the effective date, a narrative row that shows the headquarters acting is the exercised evidence, and an intended-only fact is an `other` row whose `Event definition:` says it is a decision (III Corps, 18 December: Bradley and Patton agree to move the headquarters from Metz to Arlon and earmark three divisions; the attack opens on 22 December). A separate state column is on the roadmap (`docs/roadmap.md`, "Ordered / effective / exercised states"), with the 7th Armored Division's move to St. Vith as the motivating case.
- **Declined, with reasons.** A numeric event confidence beside the location confidence is declined for the third time: `confidence` already scores the location and its sources, the `Event support:` and `Location support:` sentences carry the event side in words, and a second number would repeat `location_basis` and the notes. A `retained_nonoperational_responsibilities` relationship is not added: `unknown` with a scoped note does the job (AFHQ, 15 September 1944). An `engagement_area` location kind is not added: `objective` with `representative_point` says it. An `inferred_from_nearby_unit_hq` basis is not added: `inferred` plus a note naming the neighbour does.

## Location provenance: location_date, location_basis

`latitude`/`longitude` answer "where", `date` answers "when". Many Batch 1 coordinates are command posts that a source lists on a different date from the claim, or town centres standing for a headquarters. Three optional columns record that:

- `location_date`: the date the coordinate is documented for. Set it equal to `date` when a source places the unit there on the claim's date.
- The offset `location_date - date` in days is not stored; `build/all_claims.csv` derives `location_temporal_offset_days`.
- `location_basis`: one value of the `location_basis` vocabulary below. Temporal bases come first: if the coordinate is from another date use `nearest_later_command_post` or `nearest_earlier_command_post`; otherwise say whether the point is a `town_centroid` (a named town standing for a headquarters whose site is not given), a `representative_point`, an `operational_area` point (sector, landing area, bridgehead), `documented_on_date` (a named site or event place for that date), or `inferred`.
- There is no separate location confidence column, and the Batch 2 corrections reconsidered one and again declined it: `confidence` is by definition the score for the location and its sources (see the rubric), `precision_km` and `location_basis` already carry the rest, and a location status column such as confirmed / last_known / interpolated / representative would repeat `location_basis` (documented_on_date, nearest earlier or later command post, operational_area or representative_point, inferred). How well a command event itself is documented is stated in the notes of command_change and activation rows from Batch 2 on, in the sentences `Event support:` and `Location support:` (high, moderate or low, with the reason); the validator warns when a command row with confidence 0.3 or less lacks `Event support:`. The relationship-level support is in `build/command_relations.csv` (`support`). `confidence`, `precision_km` and the basis together say how far the coordinate can be trusted. A coordinate from another date or a town centroid should carry a wider `precision_km` and, where the row's own date is not documented, `confidence` 0.5 or 0.3. Older rows (before Batch 1) are left blank unless their notes say where the coordinate came from.

Validator checks: error when a temporal basis has no date, and for a `landing` row whose coordinate is a `town_centroid` or a command post from another date; warning when `location_date` differs from `date` but the basis is blank or `documented_on_date`, when a corps, army or army-group headquarters is only a town centroid with `precision_km` under 5, and when a corps or army sector is recorded as an exact `front_line_point`. `python scripts/audit_command_location.py` lists the counts per pattern.

### What `confidence` means

`confidence` is the score of the claim's **date and place**: how exactly the location is documented, how many independent source families support it, and (for 0.3) whether the date itself is approximate. The levels are rules, not probabilities, and they are comparable across rows only in that sense.

- It **is not** the probability that the event happened, and it **is not** a measure of how well the event is documented. A command change with a precisely documented date and an approximate headquarters place (a town centre, a representative point) scores 0.3 or 0.5.
- The effect is large: of the 96 `command_change` claims, 12 score 0.7 or more, 63 score 0.5 and 21 score 0.3. A filter `confidence >= 0.7` would remove 84 of them (88%), 16 of which carry an `Event support: high` sentence in `notes`.
- How well the event itself is documented is said in words, in the `notes` sentence `Event support:` (high, moderate or low, with the source; 70 of the 566 claims have one, from Batch 2 on, and the validator asks for it on command rows at 0.3 or less). How well the command relationship is documented is the `support` column of `build/command_relations.csv`.
- For a conflict group the cap applies: the preferred claim is at most 0.7, an alternate or disputed claim at most 0.5, whatever the quality of the sources.
- The column keeps its name for compatibility. A separate numeric event confidence was declined three times (see "Location provenance" and the roadmap); the documented meaning is date and place.

### What a location point can mean

`latitude` and `longitude` are what the claim's point stands for (`location_represents`), and `location_basis` and `precision_km` say how it was fixed and how far to trust it. A point is **usually a place's centre, not the unit's measured position**. As guidance (not a stored column), the two columns classify the 566 claims on 26 October 2026 as follows:

| the point is | rule | claims |
|---|---|---|
| an objective | `location_represents` objective | 68 |
| representative of an area, a line or a route | `location_represents` sector_center (130), main_body (21), front_line_point (62) or approach_route (6), whatever the basis | 219 |
| a headquarters documented on the claim's date | headquarters with basis `documented_on_date` | 38 |
| a headquarters taken from another date or inferred | headquarters with basis `nearest_earlier_command_post` (38), `nearest_later_command_post` (40), `inferred` (3) or `operational_area` (1) | 82 |
| a town centre standing for a headquarters | headquarters with basis `town_centroid` | 142 |
| undetermined without reading the row | headquarters with a blank basis | 17 |

(211 claims have a blank `location_basis`: 194 of them are classified by `location_represents` alone, the 17 headquarters are not.) The mapping of the groups to "observed", "inferred" or "representative" in a given use is the user's choice; the table says which facts are available.

Using the points: plot a point as "the unit was here" only for a headquarters documented on the date, or a main body whose precision is small. A distance between two claim points is the distance between two units only when both points are of that kind, and the sum of the two `precision_km` radii is smaller than the distance. For everything else a point is an indication of the area of operations, with `precision_km` as its radius.

### Note labels

Use short labelled sentences in `notes` so the sources for each kind of statement stay separate: `Event date: ...`, `Location: ...`, `Relationship: ...`. Not every row needs all labels; the reviewed Batch 1 rows use them. The labels are a **controlled vocabulary** (`note_label` in `vocabularies.json`), frozen on 26 October 2026 at the set the data used then (19 labels, 632 uses in 118 of the 566 rows); the validator rejects any other label. The number in each description is how often the label was used when the set was frozen.

| label | what the sentence says |
|---|---|
| `Event date:` | The source for the date of the event, and how the date was fixed (108 uses at the time the set was frozen). |
| `Event definition:` | What event this row means, needed when rows in a conflict group differ in event type or definition, for example a landing against an arrival (106). |
| `Event support:` | How well the event itself is documented, in words (high, moderate, low) with the source; `confidence` scores the location, this sentence the event (70). |
| `Location:` | What the point stands for and which source places it (100). |
| `Location support:` | How well the location is documented, in words, with the source (70). |
| `Location support fallback:` | The location support when the point is only a fallback such as a sector point (1). |
| `Location caveat:` | A doubt about the place name or the point that the row's coordinates do not remove (3). |
| `Location approximate:` | The point is approximate and says how (1). |
| `Coordinates:` | How the numbers were obtained: gazetteer, centroid, measured on a map (55). |
| `Coordinate check:` | The outcome of a coordinate or speed check against another claim (1). |
| `Relationship:` | The source for the command relationship of the row (102). |
| `Command support:` | How well the command event (start of command, hour, date) is documented (1). |
| `Opponents:` | What is and is not covered by `engaged_with` (1). |
| `Objective check:` | Why `location_represents` objective holds on the row date (8). |
| `Commander:` | The source for the commander named in the row (1). |
| `Context:` | Background that explains the row but does not belong to it (1). |
| `Later:` | What later sources or rows show about the same fact (1). |
| `Activity:` | The basis of the row's `activity_status` and, for a change to an existing row, the old value, the new value and the reason (pilot, October 2026; see `docs/activity_status_design.md`). |
| `Search:` | What was searched and not found, and where (1). |
| `Review:` | A later review's correction of the row and what it changed (1). |

**What counts as a label.** The validator looks at the start of every sentence of `notes` (the start of the cell, or after `. `, `; `, `] ` or `) `) for `Phrase: ` or `Phrase (qualifier): `. When the phrase has the shape of a label (a capital letter, then at most two more words, all lower case) it must be one of the labels above, spelled exactly (`Location support:`, not `Location Support:` or `location support:`), otherwise the row fails with `unknown label`. A qualifier in parentheses is free text and does not change the label (`Relationship (sequence):`, `Objective check (Batch 2 review):`). Lead-ins that name a source, a batch or an id are prose and are not checked: `CMH ETO-OB chronology:`, `Breakout-28 p577:`, `Batch 2 review:`, `Wikipedia:` (a capital letter after the first word, a digit or a hyphen makes a phrase prose; `Wikipedia` is the one source name that has label shape and is exempted by name). Labels in the middle of a sentence and the other columns are not checked.

**Adding a label.** Do it in one change (one pull request, one commit): (1) add the label to `note_label` in `schema/vocabularies.json` with a one-line definition (what the sentence says, and when to use it instead of an existing label); (2) add it to the table above (and change the count in the first paragraph); (3) add a line to `docs/changelog.md`; (4) use it in at least one row in the same change, or say why none yet; (5) run `python scripts/validate.py`. If a `scripts/` check needs to read the new label (as `Event support:` and `Event definition:` are read by the validator and the audits), change it in the same commit. A label is not renamed or removed while a note uses it; rewrite the notes in the same change. Before inventing a label, check whether an existing one fits.

## Operations (`data/operations.csv`, `data/operation_relations.csv`, `data/operation_exceptions.csv`, `data/operation_places.csv`)

Claims point at one operation row through `operation_id`. The operations table replaces the earlier free-text columns `campaign`, `operation_name` and `sub_operation_name` (migration: `scripts/migrate_operations.py`; how each claim was moved: `docs/review/operations_backfill.md`).

### data/operations.csv (hand-maintained)

| column | meaning |
|---|---|
| `operation_id` | Stable key, `OP-` plus upper-case words (`OP-EPSOM`, `OP-CAMP-RHINELAND`). Never renamed or reused. |
| `name` | Full name (`Operation Epsom`, `Rhineland campaign`). |
| `short_name` | The short label used by the derived columns and the old data (`Epsom`, `Rhineland`). |
| `alt_names` | `;`-separated other names, including the other side's codename (`Anvil`; `Watch on the Rhine`). |
| `op_type` | `umbrella`, `campaign`, `operation`, `battle` or `phase` (see the table below). |
| `parent_operation_id` | The operation this one is part of (blank for a top-level row). Parent/child is the only containment link; it must be acyclic. |
| `start_date`, `end_date` | Inclusive `YYYY-MM-DD`. |
| `date_basis` | `cmh_streamer`, `official_history`, `secondary` or `derived` (a note says how). |
| `parent_date_exception` | Why the row's dates fall outside its parent's (blank when they do not). Without it the validator warns. |
| `theater` | A `theater` vocabulary value. A child operation has its parent's theater, and a claim has its operation's theater (validator errors). One holding umbrella per front labels rows outside named campaigns: `OP-PRE-INVASION` and `OP-POST-SURRENDER` (`western_europe`); `OP-FRONT-EASTERN`, `OP-FRONT-MEDITERRANEAN`, `OP-FRONT-BALKANS`, `OP-FRONT-SCANDINAVIA`, `OP-FRONT-NORTH-AFRICA`, `OP-HOME-GERMANY`, `OP-FRONT-PACIFIC`, `OP-FRONT-CBI`, `OP-FRONT-ATLANTIC`, `OP-FRONT-ARCTIC`, `OP-FRONT-HOME`, `OP-FRONT-OTHER` (all `date_basis derived`, dates in their notes). |
| `sub_theater` | Optional sub-theater (vocabulary `sub_theater`), a child of the operation's `theater`. Existing operations may leave it blank. A child operation stays in its parent's sub-theater when the parent has one. |
| `nationality_scope` | A nationality `name` from `data/nationalities.csv` (`Allied`, `Germany`, ...) or `All`: whose name or concept the row is (a German codename is its own row, linked to the Allied battle). Foreign key to `nationalities.name` (also allowing `All`). |
| `reference_ids` | `;`-separated `reference_id`s from `data/references.csv` that source the name and dates. |
| `primary_place_id` | Optional sourced map pin, a `place_id` from `data/places.csv`. Blank on campaigns, umbrellas, fronts, and any operation that should not be reduced to one point. When filled, `data/operation_places.csv` has a matching `role=primary` row. The pin is not a computed centroid (Task 2, OB2, OB6). |
| `notes` | Contested boundaries, placement decisions, what the row is for. Required when `reference_ids` is empty or the dates are `derived`. |

`op_type`: `umbrella` is a planning or command umbrella that contains campaigns (Overlord), or a holding umbrella for dates no campaign covers (`OP-PRE-INVASION`, 1 September 1939-5 June 1944: a claim dated before the first CMH streamer needs no campaign; a claim dated before its theater's date floor in `schema/theaters.json` is an error (the global floor is 7 July 1937); `OP-POST-SURRENDER`, 12 May-31 December 1945 (end a working bound): a claim dated after the last streamer ends needs no campaign; both are `western_europe`; rows of other theaters use the per-front umbrellas `OP-FRONT-*` and `OP-HOME-GERMANY`, which need no campaign at any date); `campaign` is a CMH campaign streamer (`date_basis cmh_streamer`: Normandy, Northern France, Southern France, Rhineland, Ardennes-Alsace, Central Europe) or a named campaign of the official histories (Brittany, Lorraine, Siegfried Line); `operation` is a named operation (Cobra, Epsom, Market Garden); `battle` a battle or siege; `phase` a stretch of a larger operation without a name of its own. The CMH streamers are the only rows that give a claim its derived `campaign`; the others sit in the tree for context.

Examples of the tree: Operation Overlord > Normandy campaign > Operation Neptune > Operation Tonga; Operation Overlord > Northern France campaign > Operation Cobra; Northern France > Brittany campaign > Siege of Brest; Ardennes-Alsace campaign > Battle of the Bulge > Siege of Bastogne; Southern France campaign > Operation Dragoon. Rows that span two campaigns (Lorraine, Siegfried Line) have no parent.

### data/operation_places.csv (hand-maintained; Task 2, OB3, OB6)

Sourced places of an operation or battle. Composite primary key `(operation_id, place_id)` — no new id series. Every row has `reference_ids`. Role vocabulary `operation_place_role`: `primary`, `secondary`, `namesake`, `landing_area`, `objective`, `representative`. At most one `primary` per operation, and it must match `operations.csv.primary_place_id`. Multi-place operations (Market Garden, Neptune's five beaches, the Scheldt, Falaise) have several rows and no primary pin. The statistical modal claim location is never auto-assigned as the pin.

Derived spatial fields (median, bounding box, 80th-percentile radius, `extent_quality` `focal` / `compact` / `broad` / `none`) live only on `build/operations.csv` and `build/operations.geojson`. They are computed from preferred coordinates after dropping headquarters rows and points 200 km or more from the first median; centroids are published only for `focal` and `compact` operations (OB4, OB5).

`build/operation_units.csv` is one row per `(operation_id, unit_id)` derived from claims and missions (direct or via a descendant operation) whose date falls in that operation's `start_date`..`end_date` window (a blank bound is open). It does not roll units up the command hierarchy. `most_specific_op_type` distinguishes a named battle from a campaign-default tag. There is no sourced `data/operation_participants.csv` in v1 (OB7, OB8). Preferred tenures that overlap the operation window fill `commander_tenure_ids` (every tenure), `commander_person_ids` and `commander_names` (each person once, first tenure in `valid_from`, `tenure_id` order). A person with two overlapping tenures, for example an acting commander later confirmed in post, is listed once; schema CM5 allows those role overlaps and they are not closed automatically (rc1 review RV12, 24 November 2026).

Point-in-time order-of-battle trees are generated by `scripts/export_oob.py` and written to `build/oob/` on every build; see `docs/oob_exports.md`.

### data/operation_relations.csv
 (hand-maintained)

`from_operation_id, to_operation_id, relation, reference_ids, note`. Relations other than parent/child: `follows`, `concurrent_with`, `supports`, `succeeded_by`, `related` (vocabulary `operation_relation`). A German and an Allied name of one battle are `related`. Endpoints must exist; a source or a note is required.

### data/operation_exceptions.csv (hand-maintained)

`claim_id, operation_id, reason`: a claim dated outside its operation's dates (a preparation or aftermath row) that is kept on the operation. The validator warns about a claim outside its operation's dates unless it is listed here, and warns about a listed claim that is in fact inside.

### Derived columns (`build/all_claims.csv`, `build/claims.geojson`, `build/operations.csv`)

`build/all_claims.csv` repeats the schema columns, inserts the derived `command_relationships` after `parent_unit_id` (rebuilt from the command-relation tables, see [Command relations](#command-relations)) and appends: `operation` (name of the claim's operation), `operation_type`, `campaign` (the CMH streamer in the chain that covers the claim's date; for a claim whose operation sits in no streamer, or whose streamer does not cover the date, the earliest-starting streamer that does), `operation_name` (the topmost operation or umbrella in the chain whose dates cover the claim's date, blank otherwise, so Overlord never labels a claim after 30 August 1944), `sub_operation_name` (the claim's own operation when it is below that) and `operation_path` (the chain, outermost first, ` > `-separated). `build/operations.csv` lists every operation with its path, depth and claim counts.

Rules checked by `scripts/validate.py`: `operation_id` exists; the chain is acyclic; a child lies inside its parent's dates (warning, silenced by `parent_date_exception`); relation endpoints exist; every row has a source or a note; a claim lies inside its operation's dates (warning, silenced by an exception row); some CMH campaign covers every claim's date (error). Naval sortie, approach and withdrawal claims whose date falls outside a battle's date window are tagged to the parent campaign (for example a 11 November 1942 Shortland sortie for the Naval Battle of Guadalcanal, 12–15 November, is tagged `OP-CAMP-GUADALCANAL`, not `OP-NAVAL-GUADALCANAL`). Do not add an `operation_exceptions.csv` row to keep an out-of-window sortie on the battle.

To add an operation: see CONTRIBUTING.md.

## References (`data/references.csv`, `data/references_meta.csv`, `data/claim_reference_roles.csv`, `build/claim_references.csv`, `build/unit_references.csv`)

**Claims point at references directly.** Each claim file has two columns after `source`:

| column | content |
|---|---|
| `reference_ids` | `;`-separated `reference_id`s (`R398;R407;R001`) in `data/references_meta.csv`, in citation order. **The source of truth** for which references support the claim. At least one is required. |
| `source_locator` | where in a reference: `R398: p. 285, 289; R407: p. 36` (reference id, then page, chapter or section; `;` between references). Only ids that are in `reference_ids`. Blank where the citation gives no page. Nothing is guessed: the 158 values were taken from `#pageNNN` fragments of the original URLs. |

The `source` text (URLs separated by ` | `) stays as the readable citation and `strength_json.source` stays as it was. `validate.py` checks that every URL and strength source in them resolves (through `data/references_meta.csv`) to an id in `reference_ids` (error), and warns when an id is listed that no citation text mentions.

**Roles.** What a reference supports is stored in the side table `data/claim_reference_roles.csv` (`claim_id, reference_id, role, basis`), not in the claim file, so that per-unit files stay one-line-per-claim readable. A link has no row (role `general`) unless there is evidence for a more specific role; a link can have several rows. Vocabulary `reference_role`: `event` (what happened), `date`, `location` (the place or the coordinates), `command_relationship`, `strength`, `general`. `basis` says why: `strength_json source`, `named in the Event date sentence of notes` (also Event definition, Location, Relationship) or `named in command_relationships`. The `location` role of a `gazetteer_geocoder` reference is derived, not stored (`build_references.derive()`; 561 rows removed when the places table was introduced), so the file holds only judgments. Roles are inferred conservatively from the claim's own text; most links are `general` and a reviewer may add a row when a source is checked for one part of a claim.

**Independent sources.** `source_family` (in `references_meta.csv` and `references.csv`) groups references that are not independent: every Wikipedia article, in any language, and the Wikipedia API are one family `wikipedia`; the US Army Center of Military History publications and the sites that republish them are `us_army_cmh`; OpenStreetMap/Nominatim is `openstreetmap`; any other site is its host name. A claim with `confidence` 0.9 should cite at least two families (`validate.py` warning). The count ignores references of `source_type` `gazetteer_geocoder` (a geocoder shows where a place is, not that the unit was there); the numbers are in `docs/methodology.md`.

Every URL in a claim's `source` column, every `formed_date_source` URL in `units.csv`, every unit source token (`listing_source`, `initial_parent_source`, for example `LEX`, `WP12AG`) and every `strength_json.source` text maps to one row of `data/references_meta.csv`; `scripts/validate.py` reports an error for a citation that does not.

`data/references_meta.csv` is hand-maintained and holds the stable `reference_id` (`R001`, never reused or renumbered), the normalised `url` (no `#fragment`, `www.ibiblio.org`), the curated `short_title`, `full_citation`, `source_type`, `source_family`, `publisher`, `license_or_status`, `reliability_note`, `used_for`, `accessed_date`, and `link_status` / `link_checked` (written by `build_references.py --check-links`). Optional matching columns: `source_token` (unit source token) and `strength_alias` (`;`-separated strength source texts). `data/references.csv` is generated from it and adds `original_url` (the archived address of a Wayback Machine link), `claims_count` (claims whose stored `reference_ids` list it), `units_count` and `first_claim_id` (the lowest claim_id listing it). `build/claim_references.csv` (columns `claim_id`, `reference_id`, `role`, `locator`) has one row per link and role, built from the stored `reference_ids`, `source_locator` and the roles table; it replaces the earlier derived roles `source` and `coordinates` (now `general` and `location`).

`source_type`: `official_history`, `unit_history`, `assignment_table`, `reference_compilation`, `encyclopedia`, `gazetteer_geocoder`, `monument_or_memorial`, `archive_document`, `news_or_web_article`, `other`. `link_status`: `ok`, `blocked_403` (the server refuses automated requests, as `history.army.mil` does), `not_found`, `error` (timeout or other failure), `unchecked`. A link status records the day of the last check only; web pages move.

Mission rows (`data/missions`) cite references the same way (`reference_ids`, `source_locator`, URLs in `source`); `data/references.csv` counts them in `missions_count` (17 November 2026), and a reference cited only by missions is not reported as uncited.

To cite a new source: see CONTRIBUTING.md ("How to cite a new source").

## strength_json

Machine-readable schema: [json/strength_json.schema.json](json/strength_json.schema.json); all JSON-in-cell columns: [../docs/json_fields.md](../docs/json_fields.md).

For a naval claim the object may carry `capabilities` with `basis` `refit` (air-naval schema pass, 13 November 2026): the figures of a dated refit that differ from the ship's class row in `data/ship_classes.csv`, each `{value, unit, reference_id, note}` with its own source; a refit record needs no personnel, vehicles or status.

For an air claim the object may carry `aircraft` (air schema pass, 13 November 2026): `{"on_hand": n, "serviceable": n, "by_type": {"AT004": {"on_hand": n, "serviceable": n}}}`. `on_hand` is the aircraft held on `as_of` (Luftwaffe Iststärke, USAAF assigned or possessed), `serviceable` those ready for operations (einsatzbereit, operational or in commission); `by_type` is keyed by a `type_id` of `data/aircraft_types.csv` (the family row when the source gives no variant). Every number is a source's own; a source may leave types unlisted, so the by_type counts may add up to less than the totals but never to more; `serviceable` never exceeds `on_hand`; `scope` is required (what part of the unit the figures cover); `basis` `reported_actual` for a return, `authorized_organization` for an establishment. A `by_type` row with no counts records only the equipment link ("equipped with the Fw 190A-8 on this date").

A JSON object (blank if no source gives figures):

```json
{"basis":"reported_actual","as_of":"1944-06-16","vehicles":{"tanks":85},"vehicle_count_type":"operational","source":"Wikipedia Operation Perch","note":"optional caveat"}
```

Keys: `basis` (required), `as_of` (required, `YYYY-MM-DD`, may differ from the row date), `personnel` (integer), `vehicles` (object name -> integer count), `vehicle_count_type` (required when `vehicles` is present), `scope` (`whole_unit`, `sub_force` or `sector`, see the `strength_json_scope` vocabulary; required whenever `personnel` is given, and the validator reports an error when it is missing; if no source says what a figure covers, leave the figure out), `source` (required), `note` (optional). A figure that a source gives for a task force, a line or a sector (for example "for the defense of the new line he had 2,500 men") is not the strength of the whole unit: mark it `sub_force` or `sector` and say so in `note`. At least one of `personnel` or `vehicles` must be present. Guns are not vehicles. Details and basis rules: [../docs/methodology.md](../docs/methodology.md). `status` (`full`, `reduced`, `heavily_depleted`, see the `strength_json_status` vocabulary): the qualitative strength a source states; a record may hold a status alone (basis, as_of and source are then still required). `build/all_claims.csv` derives the column `strength_status` from it.

## Vocabularies

### theater

Theater of the claim row: the front or rear area where the unit was on the claim date (a row may differ from the unit's primary theater in data/units.csv). The unit's `theater` may be a single code or pipe-separated codes when the unit served in more than one theater; claim and operation `theater` remain a single code, and the claim's operation must carry the same theater as the claim. The two-level list, bounding boxes, date floors, official equivalents and sources live in [`schema/theaters.json`](theaters.json) and are described in [docs/theaters.md](../docs/theaters.md). The values below are the codes allowed in the `theater` column: the top-level theaters, plus four legacy sub-theater codes already used in published data (`north_africa`, `balkans`, `scandinavia`, `home_germany`).

| value | meaning |
|---|---|
| `western_europe` | Northwest Europe and France: the 1940 campaign in the West, the 1940-1944 occupation of France, Belgium, the Netherlands, Luxembourg and the Channel Islands, staging in Great Britain, and the campaign from the Normandy landings to the end of the war in the West (including Germany, Austria and Czechoslovakia as the Western Allies advanced), plus southern France from the Dragoon landings (15 August 1944) on, because the project's Western Front scope includes the Riviera-to-Rhine campaign. |
| `mediterranean` | Italy, Sicily, Sardinia, Corsica and the Mediterranean Sea (southern France only before the Dragoon landing, for example staging in Italy or Corsica; from 15 August 1944 southern France is western_europe). Sub-theaters include `italy`, `north_africa`, `balkans` and `middle_east`. |
| `north_africa` | Libya, Egypt, Tunisia, Algeria and Morocco campaigns (1940-1943). Legacy theater code; also a sub-theater of `mediterranean`. |
| `eastern_front` | Germany/Axis versus the USSR (Soviet Union, Poland, Baltic, Romania, Hungary, Slovakia, Finland), including German territory as the Red Army reached it (East Prussia, Silesia, Pomerania, the Oder front, Berlin). |
| `balkans` | Yugoslavia, Albania, Greece, Bulgaria and the Aegean islands (German occupation, anti-partisan operations and the 1941 and 1944-1945 campaigns). Legacy theater code; also a sub-theater of `mediterranean`. |
| `scandinavia` | Norway and Denmark (the 1940 invasion and the occupation to May 1945). Finland is eastern_front. Legacy theater code; also a sub-theater of `arctic`. |
| `home_germany` | Germany as then constituted (the 1937 Reich plus annexed Austria, the Sudetenland, the Protectorate of Bohemia and Moravia and the annexed Polish areas) as a rear or home area: forming, training, refitting and the replacement army (BdE), at places that were not then in a combat zone. Rows in Germany in the path of the Western Allies are western_europe; rows in the path of the Red Army are eastern_front. Legacy theater code; also a sub-theater of `home_front`. |
| `pacific` | Pacific Ocean areas and Southwest Pacific, including Japan, the Philippines, the Dutch East Indies, the Aleutians and the eastern Pacific (Hawaii and the approaches to the Americas). Bounding boxes cover both sides of the antimeridian. |
| `cbi` | China-Burma-India theater (China, Burma, India, Indochina). Claims may date from 7 July 1937. |
| `atlantic` | Atlantic Ocean and the air and naval war fought mainly at sea (the Battle of the Atlantic). Arctic convoys may also be filed under `arctic` / `arctic_convoys`. |
| `arctic` | Norway, Denmark and the Arctic approaches, including the Arctic convoy routes. Existing rows may keep `scandinavia`. |
| `home_front` | Rear and home areas that were not then a combat zone. Existing German rear-area rows may keep `home_germany`. |
| `other` | Anything that does not fit above (for example East Africa). Explain in notes. The Middle East is a sub-theater of `mediterranean`. |

**Theater (decision Scott, 9 November 2026: keep out-of-theater data, each row with its own theater).** Until 9 November 2026 `theater` was one of the columns repeated from `data/units.csv`, so every claim of a unit had the unit's primary theater and rows on other fronts could not be told apart. Now each claim row carries the theater of its own place and date; the unit's `theater` stays its primary theater (or, from 27 November 2026, a pipe-separated list when the unit served in more than one theater). Rules: (1) the claim's operation has the same theater (`scripts/operations.py`, error); (2) the CMH campaign streamers are Western Front campaigns, so only `western_europe` rows dated 6 June 1944-11 May 1945 need one (rows of other theaters are filed under their front's holding umbrella and get a blank derived `campaign`); (3) `scripts/check_coordinates.py` uses the loose bounding boxes in `schema/theaters.json` (including `atlantic` and `other`, and both sides of the Pacific antimeridian); (4) a claim or mission dated before the theater's date floor in that file is an error (the global floor is 7 July 1937; most European theaters use 1 September 1939). Choosing the value: prefer a top-level theater, and set `sub_theater` when you know the child area; the four legacy codes above remain valid in the `theater` column. The backfill of 9 November 2026 is described in `docs/methodology.md` ("Theater").

### sub_theater

Optional child of the row's `theater`. The allowed values are the sub-theater codes in `schema/theaters.json` (vocabulary `sub_theater`): under `western_europe`, `britain`, `france_low_countries`, `southern_france`, `germany_west`; under `mediterranean`, `north_africa`, `italy`, `balkans`, `middle_east`; under `eastern_front`, `poland`, `soviet_union`, `finland`, `germany_east`; under `pacific`, `central_pacific`, `south_pacific`, `southwest_pacific`, `north_pacific`, `aleutians`, `japan_home`; under `cbi`, `china`, `burma`, `india`, `indochina`; under `atlantic`, `north_atlantic`, `mid_atlantic`, `caribbean`; under `arctic`, `scandinavia`, `arctic_convoys`; under `home_front`, `home_germany`, `home_britain`, `home_united_states`, `home_japan`; under `other`, `east_africa`. Existing rows may leave the field blank. If `theater` itself is a legacy sub-theater code, leave `sub_theater` blank or equal to that code.

### nationality

Defined by the lookup table `data/nationalities.csv` (see "nationalities columns" below), not by `vocabularies.json`. The `name` is the value used in `units.nationality`, `claims.nationality` and `operations.nationality_scope`; its lowercase form is the folder under `data/claims/`; the `code` is the prefix of every `unit_id` of that nation (GER for Germany, CAN for Canada, ...). Add a row to the table before adding the first unit of a new nation (Italy, USSR, Japan, ...). `Allied` is an explicit value of kind `multinational` for combined headquarters (AFHQ, SHAEF, First Allied Airborne Army); the unit records do not say which nation staffed them, so it was not replaced.

### relationship

Meaning of the `relationship` column of `data/command_relations.csv` (and of the `relationship` key of the entries rebuilt for `build/all_claims.csv`).

| value | meaning |
|---|---|
| `organic` | A constituted component of the formation: its own regiments, battalions or battle groups, or a unit that is part of the parent's table of organisation. Do not use for a division, corps or army that is assigned to a higher headquarters (use assigned or unspecified_subordination). |
| `assigned` | The unit was assigned to this formation: the source says 'assigned', or names the unit as a standing member of the headquarters' order of battle for a period not described as temporary, with no attachment language. Includes army to army group and corps to army. |
| `attached` | The unit was attached to this formation (a temporary or task-organised subordination) on the row's date; use only where the source says attached or shows a temporary tasking. |
| `unspecified_subordination` | The source shows the unit subordinate to this formation on the date but does not distinguish assigned from attached (for example the CMH ETO-OB assignment tables' single corps column). Never convert to attached or assigned without a source. |
| `operational_control` | This formation exercised operational (tactical) control over the unit, whether or not the unit was one of its assigned or attached components. |
| `administrative_control` | This formation held administrative, supply or personnel responsibility for the unit while another formation had operational control. For air units the pair is usual: a US group is *assigned* (standing) to one command and *attached* (or under `operational_control`) to a tactical air command; both chains are held at once (relationship classes differ, so no contradictory overlap is raised) and `who_controls.py` prints them as the operational chain and the administrative chain (docs/air_naval_pilot.md section 9.4). |
| `supporting` | The unit was in direct support of this formation without being part of it. |
| `coordinating` | This formation coordinated the unit's operations with others without commanding it (for example 21st Army Group's coordination of both army groups until 1 September 1944). |
| `reserve` | The unit was held in this formation's (or the high command's) reserve. |
| `unknown` | A formation is named by the source but how it relates to the unit is not stated (for example AFHQ's retained supply, administration and civil-affairs responsibility in the area overrun on 15 September 1944, a theater function not stated as control of the unit). |

### allegiance_side

Meaning of the `side` column of data/nation_allegiance.csv (vocabulary `allegiance_side`): `Allied`, `Axis`, `neutral` (not at war; a declared non-belligerence such as Italy's from September 1939 to June 1940 is `neutral` with the note saying so), `co-belligerent` (fought alongside the Allies without being one of the Allied powers: the Kingdom of Italy from 13 October 1943), `non-aligned-belligerent` (at war, declared or not, but on neither the Allied nor the Axis side: the USSR 1 September 1939 to 6 October 1939 and 30 November 1939 to 13 March 1940, Finland in the Winter War; added 15 November 2026, Scott t427u; `Resolver.camp` gives it no camp, as for `neutral`, so the same-side check of `engaged_with` never fires for it). `allegiance_conflict` has two values: `WW2` and `SJW2` (old text: "one value, `WW2`", stale since the Sino-Japanese War commit of 15 November 2026).

### identification_basis

Optional claim column identification_basis: how the unit was identified in the source behind the claim. Blank means the basis is not recorded.

- `prisoners`: Identified from prisoners (statements or documents of prisoners taken from the unit).
- `captured_documents`: Identified from captured documents, such as orders, returns or marked maps.
- `observation`: Identified by observation, such as ground observation, air reconnaissance or patrol reports.
- `signals_intercept`: Identified from intercepted radio or telephone traffic.
- `own_records`: Identified from the unit's own records or the records of its own side (war diaries, orders, returns).
- `other`: Identified in another way; the claim's notes say how.

### reported_strength_status

Optional stored claim column reported_strength_status: the qualitative strength the source itself states for the unit, as recorded by the reader. It is separate from the derived build column strength_status (destroyed flag, else strength_json.status, else unknown), which is unchanged. Blank means not recorded.

- `full`: A source describes the unit as at full strength.
- `reduced`: Source states significant losses or reduced combat power.
- `heavily_depleted`: Source states the unit was a small fraction of its strength.
- `destroyed`: Source states the unit was destroyed or ceased to exist as a fighting formation.

### loss_category

The category column of data/losses_and_captures.csv: what was lost or captured in the reported figure.

- `prisoners`: Personnel taken prisoner.
- `killed`: Personnel killed.
- `wounded`: Personnel wounded.
- `missing`: Personnel missing.
- `captured_equipment`: Equipment or materiel captured by the other side.
- `destroyed_equipment`: Equipment or materiel destroyed.

### event_kind

The event_kind column of data/events.csv: the kind of event that is not a unit location.

- `sabotage`: Sabotage of a railway, installation, cable or other target.
- `bridge_demolition`: A bridge blown or otherwise demolished, by either side.
- `air_raid`: An air attack on a place, installation or force.
- `resistance_action`: An action by a resistance or partisan group other than sabotage.
- `other`: Another dated event that is not a unit location; the row says what.

### lineage_kind

Meaning of the kind column of data/unit_lineage.csv: how a successor unit record continues a predecessor record. Each unit record stays separate; a lineage row only links them.

| value | meaning |
|---|---|
| `redesignation` | The same formation takes a new designation; personnel and organisation continue (for example the 462nd Infantry Division becoming the 462nd Volksgrenadier Division). |
| `reconstitution_from_remnants` | The predecessor was destroyed or broken up and the successor was formed with its remnants (usually together with a new or forming formation), as the source states. |
| `absorbed_into` | The predecessor (for example a division still forming) was merged into or renamed as the successor and ceased to exist on its own. |
| `formed_from_remnants` | A different kind of formation was formed from the remnants of the predecessor (for example a panzer brigade formed from the remnants of a panzergrenadier division). |

### relationship_date_basis

Where the start and end dates of a command relation come from (`date_basis`, `stated_date_basis` and `stated_effective_to_basis` columns; `valid_from_basis` and `valid_to_basis` take these values plus `claim_date`, `inferred_from_next_claim` and `open_at_last_claim`, see the `relation_start_basis` and `relation_end_basis` vocabularies in `vocabularies.json`).

| value | meaning |
|---|---|
| `order` | A named order or message gives the date. |
| `assignment_table` | A dated assignment table such as CMH ETO-OB. The table date may differ from the day command actually passed. For a relation start it is the date of the table row in which the entry began (see "Start of a table-based interval"). |
| `narrative` | A narrative history or reference work states the date. |
| `inferred` | The date is inferred from other rows; treat as approximate. |

### relation_start_basis, relation_end_basis, relation_claim_role, relation_overlap_kind

Vocabularies of the command-relation tables (see [Command relations](#command-relations)); the meanings are in `vocabularies.json`.

| vocabulary | column | values |
|---|---|---|
| `relation_start_basis` | `command_relations.valid_from_basis` | the values of `relationship_date_basis`, plus `claim_date` (no source dates the start: `valid_from` is the first claim that lists the relation) |
| `relation_end_basis` | `command_relations.valid_to_basis` | the values of `relationship_date_basis`, plus `inferred_from_next_claim` (end = the day before the next claim that no longer lists it, `valid_to_earliest` = the last claim that does) and `open_at_last_claim` (still listed at the unit's latest claim, `valid_to` blank) |
| `relation_claim_role` | `command_relation_claims.role` | `asserts_start`, `asserts_end`, `asserts_start_and_end`, `observed_during` |
| `relation_overlap_kind` | `command_relation_overlaps.kind` | `transfer_dates_differ`, `concurrent_by_source` |

### location_basis

How the coordinate relates in time and place to the claim's date (`location_basis` column).

| value | meaning |
|---|---|
| `documented_on_date` | A source places the unit, event or headquarters at this location on the claim's date. |
| `nearest_later_command_post` | The coordinate is the nearest command post listed after the claim's date; the position on the date itself is not documented. |
| `nearest_earlier_command_post` | The coordinate is the nearest command post listed before the claim's date; the position on the date itself is not documented. |
| `representative_point` | A point chosen to stand for an area, front or named objective (not a documented position). Use it when `location_represents` is `objective` and the unit or headquarters was not at that place on the date. |
| `town_centroid` | The coordinate is the centre of a named town or commune; the source does not locate the headquarters or event more precisely. |
| `operational_area` | A point inside the area of operations (sector, landing area, bridgehead) rather than a headquarters or exact position. |
| `inferred` | Inferred from the unit's movements or other rows rather than stated. |

### claim_status

How a row relates to competing claims. Rows with a conflict_group_id must use preferred, alternate or disputed as below; rows with no conflict are always preferred.

| value | meaning |
|---|---|
| `preferred` | A non-conflicted claim, or the best-supported claim in a conflict group. |
| `alternate` | A competing claim judged less likely than the preferred one in the same conflict group. |
| `disputed` | One of several competing claims where no source is judged better; a group with no preferred row has all rows disputed. |

### echelon

Organisational level of the unit.

| value | meaning |
|---|---|
| `army_group` | Army group or equivalent theater command (for example 21st Army Group, Army Group B). |
| `army` | Army or panzer group. |
| `corps` | Corps. |
| `division` | Division. |
| `brigade` | Independent brigade. |
| `regiment/battle_group` | Regiment-sized or smaller ad hoc formation such as a Kampfgruppe or an Allied combat command. |
| `battalion` | Battalion-sized or smaller formation that is only an opponent or a component of a larger unit (for example a heavy tank battalion); rank 1. Regiments and regiment-sized battle groups keep `regiment/battle_group`. |
| `other` | Higher or special headquarters that fit no level above (for example OB West). |
| `air_flight` | Air element below or not organised as a squadron: a numbered or communication flight, a servicing echelon or section, a trials or development unit, a glider or parachute servicing unit, a forward staging post, an air-sea rescue marine craft unit (from 8g; a boat unit administered by Coastal Command, kept on the air ladder with its group) (air ladder, rank 19, no id letter; added 19 November 2026, chunk 8 decision M5 widened to rule 26; only with a base and a traced parent, and with the incidental-coverage sentence). |
| `air_squadron` | Air squadron: a Staffel, a US squadron or a RAF squadron (air ladder, rank 20, no id letter). |
| `air_group` | Gruppe, US group or RAF **wing** (rank 21, no id letter; the level counts, not the name). |
| `air_wing` | Geschwader, US combat wing or RAF **group** (rank 22, no id letter). |
| `air_division` | Jagddivision or Fliegerdivision, US air division, bomb division, command or tactical air command (rank 23, no id letter). |
| `air_corps` | Fliegerkorps or Jagdkorps (rank 24, no id letter). |
| `air_force` | Luftflotte, numbered US air force or RAF command (rank 25, no id letter). |
| `naval_unit` | Ship (naval ladder, rank 10, no id letter). |
| `naval_division` | Naval division or flotilla (rank 11, no id letter). |
| `naval_squadron` | Naval squadron (rank 12, no id letter). |
| `task_group` | Task unit or task group; Western Front Task Forces still stored as `US-TG-` ids also remain here. A task organisation may be a placeholder that holds relations only, or active with dated claims when a source places the force at a place (rank 13, no id letter). |
| `task_force` | Numbered task force (US Task Force 16, 17, 61, 67 and the like). Outranks a task group and is outranked by a fleet. May be a placeholder or active with dated claims (rank 14, no id letter). |
| `fleet` | Numbered fleet or naval command (rank 15, no id letter). |

### branch

Service or arm, assigned from the unit name.

| value | meaning |
|---|---|
| `Army` | Regular army (including infantry and static divisions). |
| `Armoured` | Armoured and panzer formations (British spelling; also used for Commonwealth and other non-US formations). |
| `Armored` | US armored formations (American spelling). |
| `Airborne` | Allied airborne formations. |
| `Waffen-SS` | Waffen-SS formations. |
| `Luftwaffe` | Luftwaffe ground formations (for example Fallschirmjaeger and Luftwaffe field divisions); also reserved for Luftwaffe flying units. |
| `Marines` | Marine ground formations (reserved; none served on the Western Front 1944-45). |
| `Air Force` | Reserved for later: air forces (RAF, USAAF, Luftwaffe flying units). |
| `Navy` | Reserved for later: naval forces. |

### location_represents

What the latitude/longitude stands for.

| value | meaning |
|---|---|
| `headquarters` | The unit's headquarters. |
| `main_body` | Where the main body of the unit was. |
| `sector_center` | The centre of the sector or landing zone the unit held or used. |
| `front_line_point` | A representative point on the unit's front line or point of contact. |
| `objective` | The place the unit captured, attacked or defended. |
| `approach_route` | A point on the unit's march or approach route. |
| `base` | The airfield, port or anchorage a flying or naval unit operates from (a base), as opposed to the target area (`objective`). |

### precision_km

Judgment estimate, in kilometres, of the radius within which the unit (or its main body) probably was. Not a surveyed error. Banded values.

| value | meaning |
|---|---|
| `1` | Exact named place tied to the date; division or smaller. |
| `3` | Village-scale point; manual override used once in the proof of concept (C0034). |
| `5` | Named town or village, approximate; or exact for corps and above. |
| `10` | Sector or beach centre (beaches are 8-10 km wide), or inferred for division or smaller. |
| `25` | Inferred for corps, or approximate for army and above; approach routes within one region. |
| `50` | Inferred for army and above, or long approach routes (for example a move from Brittany). |

### confidence

Numeric 0-1 score applied by rule from location quality and source families. Only these five levels are used; 0.1 is a flag for a claim that is likely not correct, never a normal position.

| value | meaning |
|---|---|
| `0.9` | Exact location and two independent source families agree (Wikipedia, CMH/HyperWar and each other domain count as separate families; several Wikipedia pages count as one). |
| `0.7` | Exact location with one authoritative source (for example the US Army CMH); or approximate location with two source families. |
| `0.5` | Exact location with one secondary source (Wikipedia, local-history page); or approximate location with one source family. |
| `0.3` | Position inferred or a representative point (HQ not tied to the date, unverified beach, front-line representative point), or the date itself is approximate. |
| `0.1` | Likely not correct: a source states a position that other, better-supported rows contradict (a map label that falls on a unit's known position in another theater, a wrong unit number, a misread date). The row is recorded only so that it shows what the source says and can later be counted to judge how reliable that source is. It is never a normal position: it is always an alternate or disputed claim of a conflict group. |

- Caps for conflicts: the preferred row of a conflict group is at most 0.7; alternate and disputed rows are at most 0.5.

- A manual override is allowed when the date itself is approximate (use 0.3) and must be explained in notes.

- 0.1 (added 29 November 2026, Scott t711u) is used only on a claim that is an alternate or disputed row of a conflict group (validate.py: an error on a preferred or ungrouped row). The note names the better-supported rows it conflicts with, says why the row is probably wrong, and says it is kept to record what the source shows. The 0.1 rows are the data for judging source reliability later (for example the share of a source's rows that end up at 0.1). Snapshots and unit histories read preferred rows only, so a 0.1 row never becomes the shown position. Missions and TO&E rows do not use 0.1.

### Operation vocabularies

`op_type`, `operation_date_basis`, `operation_relation` and `operation_place_role` (the values of `op_type`, `date_basis` and `relation`) are defined in `schema/vocabularies.json` and described under "Operations" above (`scripts/operations.py` reads them from there); `nationality_scope` takes the names of `data/nationalities.csv` plus `All`. The CMH campaign streamers and the other operations are rows of `data/operations.csv`, not vocabulary values.

### event_type

One primary event per row.

| value | meaning |
|---|---|
| `landing` | Seaborne or airborne landing, including D-Day assault landings. |
| `arrival` | Reaching the front or the beachhead after the landing phase. |
| `attack` | Offensive action. |
| `defense` | Defensive action. |
| `counterattack` | Counterattack. |
| `relocation` | March or move. |
| `withdrawal` | Withdrawal or retreat. |
| `surrender` | Surrender. |
| `capture` | Taking a named place or position. |
| `destruction` | Unit destroyed. |
| `command_change` | Commander or command responsibility changes. |
| `hq_move` | Headquarters moves. |
| `hq_observation` | A source (a command-post list, situation map or report) records the headquarters at a place on the date; it does not state that the headquarters moved on that date (use `hq_move` where a dated movement source exists). |
| `regroup` | Assembly, reorganisation, relief in place. |
| `activation` | A formation becomes operational, or is activated or constituted as a headquarters or unit (for example 12th Army Group becoming operational on 1 August 1944). |
| `subordinate_assignment` | A source (a CMH assignment table or an order) lists the unit under a higher headquarters, or lists a headquarters' first subordinate unit, from this date; it says nothing about when command was first exercised or when a headquarters became operational. Use `activation` only where a source documents the operational start (taking a sector, command or mission). |
| `redesignation` | The same formation takes a new designation (identity continues; for example XVIII Corps becoming XVIII Airborne Corps). |
| `commissioning` | A ship or boat is launched, commissioned or taken into service. |
| `sortie` | A flying unit's sorties or a ship's or submarine's sortie or patrol from its base (a documented mission, not a relocation). |
| `other` | Headquarters decisions, air attack on a headquarters, units at their station. |

### strength_status (derived)

Qualitative strength in `build/all_claims.csv`; derived, not stored: `destroyed` when the claim's `destroyed` flag is true, else `strength_json.status` (`full`, `reduced`, `heavily_depleted`; vocabulary `strength_json_status`), else `unknown`.

| value | meaning |
|---|---|
| `full` | A source describes the unit as at full strength. |
| `reduced` | Source states significant losses or reduced combat power. |
| `heavily_depleted` | Source states the unit was a small fraction of its strength. |
| `destroyed` | Unit destroyed or ceased to exist as a fighting formation. |
| `unknown` | No source states the strength. |

### strength_json_basis

Meaning of the basis field inside strength_json.

| value | meaning |
|---|---|
| `reported_actual` | A unit report or operational count relayed by the source (for example working-order tank returns). |
| `authorized_organization` | Establishment or table-of-organisation strength, not an actual count. |
| `estimate` | Rounded, approximate or retrospective figure, or a landing tally. |
| `refit` | A dated change of a ship's capabilities from its class figures; carried as `capabilities` inside `strength_json`. |

### strength_json_vehicle_count_type

What the numbers in strength_json.vehicles mean.

| value | meaning |
|---|---|
| `operational` | Vehicles in working order. |
| `on_hand` | Vehicles on hand, working order not stated. |
| `unknown` | The source does not say what the count means (for example vehicles committed in one action). |

### strength_json_scope

What part of the unit the figures in strength_json describe. Required whenever personnel is given (the validator reports an error if it is missing).

| value | meaning |
|---|---|
| `whole_unit` | The figure covers the whole unit (division, brigade, ...) as the source states it. |
| `sub_force` | The figure covers only part of the unit: a battle group, a detachment or the force available for one task or line. |
| `sector` | The figure covers the forces in a sector or area that is not the unit's own organisation (for example the defenders of a line or beach, or all the forces landed on a beach). |

### scope

Scope marker of a unit (`units.scope`).

| value | meaning |
|---|---|
| `in_scope` | Inside the current scope (the default; blank means `in_scope`). |
| `out_of_scope` | Outside the current scope; recorded in the unified `build/` files; the who_controls grid still defaults to in-scope ground subjects. |

### ship_type

US hull classification codes for a unit with echelon `naval_unit` and for ship classes.

| value | meaning |
|---|---|
| `BB` | battleship |
| `BC` | battlecruiser |
| `BM` | monitor (added 15 November 2026; class row SC213 added 16 November 2026) |
| `CV` | fleet aircraft carrier |
| `CVL` | light aircraft carrier |
| `CVE` | escort carrier |
| `CA` | heavy cruiser (also the German Panzerschiff, noted) |
| `CL` | light cruiser |
| `DD` | destroyer |
| `DE` | destroyer escort (also the Royal Navy escort destroyer, for example the Hunt class) |
| `PF` | frigate |
| `CORV` | corvette |
| `TB` | torpedo boat |
| `PG` | gunboat or sloop |
| `CM` | minelayer |
| `AM` | minesweeper |
| `SS` | submarine (midget submarines noted) |
| `AGC` | amphibious force flagship, a headquarters ship (added 16 November 2026 for USS Ancon, Normandy chunk 1; not a combatant) |
| `APA` | attack transport (added 16 November 2026 for USS Bayfield, a force flagship of Operation Neptune; not a combatant) |
| `AV` | seaplane tender or seaplane carrier (added 16 November 2026 for HMS Albatross, Normandy chunk 2) |

### mission_status, mission_type, mission_target_category

Vocabularies of the missions table (decision J1, 17 November 2026; see "missions columns"). `mission_status`: `preferred`, `alternate`. `mission_type`: `bombing`, `dive_bombing`, `strafing`, `armed_reconnaissance`, `fighter_sweep`, `escort`, `area_patrol`, `close_support`, `photo_reconnaissance`, `visual_reconnaissance`, `night_fighter_patrol`, `airborne_drop`, `glider_tow`, `resupply_drop`, `leaflet`, `air_transport`, `other`. `mission_target_category`: `bridge`, `rail`, `marshalling_yard`, `road_junction`, `airfield`, `coastal_battery`, `fortification`, `troops`, `armour`, `motor_transport`, `fuel_or_ammunition_dump`, `v_weapon_site`, `port_or_shipping`, `headquarters`, `area`, `other`. Definitions in `vocabularies.json`. The existing event type `sortie` stays in the claim vocabulary (naval sorties and patrols); a flying unit's mission is a mission row from now on, not a `sortie` claim.

### aircraft_role

Role of an aircraft type (`role` of `data/aircraft_types.csv`; jet propulsion is not a role): `fighter`, `night_fighter`, `fighter_bomber`, `ground_attack`, `light_bomber`, `medium_bomber`, `heavy_bomber`, `reconnaissance`, `transport`, `glider`, `liaison`, `maritime_patrol`. Meanings: `schema/vocabularies.json`.

### aircraft_performance_key

Keys of `performance_json` (aircraft types): `max_speed`, `range`, `service_ceiling`, `armament`, `bomb_load`, `crew`; each `{value, unit, reference_id, note}`, absent when no source gives it.

### ship_capability_key

Keys of `capabilities_json` (ship classes) and of the `capabilities` object of a refit: `standard_displacement`, `speed`, `main_armament`, `secondary_armament`, `anti_aircraft`, `torpedo_tubes`, `aircraft`, `complement`. Each is `{value, unit, reference_id, note}`; a key is absent when no source gives it.

### boolean

Boolean fields (established, disestablished, destroyed) use lowercase text.

| value | meaning |
|---|---|
| `true` | True. |
| `false` | False. |

### record_status

Research state of a unit record in data/units.csv.

| value | meaning |
|---|---|
| `placeholder` | Identity only: the unit exists in the table so that other records can point to it. No claim file. Not a claim about its location. |
| `partial` | A claim file exists but coverage is known to be incomplete (for example only some operations are done). |
| `active` | A claim file exists. |

### source_token

Short tokens used in listing_source and initial_parent_source. See docs/sources.md and docs/methodology.md (Placeholder units).

| value | meaning |
|---|---|
| `LEX` | Lexikon der Wehrmacht (lexikon-wehrmacht.de), the unit's own page or its timeline tables. |
| `DEW6` | de.wikipedia 'Schematische Kriegsgliederung der Wehrmacht fuer die Operation Overlord' (German order of battle for 6 June 1944). |
| `WP12AG` | en.wikipedia 'Twelfth United States Army Group' (order of battle, 8 May 1945). |
| `WP6AG` | en.wikipedia 'Sixth United States Army Group' (order of battle, 8 May 1945). |
| `WP21AG` | en.wikipedia '21st Army Group'. |
| `WPNORM` | en.wikipedia 'List of Allied forces in the Normandy campaign'. |
| `WPMG` | en.wikipedia 'Operation Market Garden order of battle'. |
| `WPBULGE` | en.wikipedia 'Battle of the Bulge order of battle'. |
| `WPDRAGOON` | en.wikipedia 'Operation Dragoon order of battle'. |
| `WPNORDWIND` | en.wikipedia 'Operation Nordwind'. |
| `WPUNIT` | The unit's own en.wikipedia article (no Wikipedia order-of-battle page above links to it). |

### Vocabularies read by the scripts

These entries of `vocabularies.json` are not field vocabularies; they hold values that used to be copied into the scripts, and the scripts read them through `scripts/common.py`:

- `echelon_rank`: `values` maps each echelon (and the smaller levels squad, platoon, company, battalion) to a rank (higher = larger formation; `other` = 8) for the hierarchy checks of `validate.py`, `audit_temporal_relationships.py` and `who_controls.py`; `display_order` is the order of echelons in `build/coverage.csv` and `docs/coverage.md`.
- `echelon_id_letter`: the letter of each echelon that ends a `unit_id` (`values`), the echelons that never carry one (`no_letter`: `regiment/battle_group`, `battalion`) and the pattern of the combat-command exception; read by the unit check of `validate.py`.
- `relationship_groups`: `standing` (organic, assigned, unspecified_subordination, unknown) and `active` (operational_control, attached); `standing` is also what decides `end_unknown` of a command relation.
- `higher_than_organic`: for each echelon, the higher echelons whose headquarters cannot be an `organic` parent.
- `source_type`: the allowed `source_type` values of `data/references_meta.csv`.
- `nationality_kind`: the allowed `kind` values of `data/nationalities.csv`. (The `alliance` vocabulary was retired with the `alliance` column on 15 November 2026; see `allegiance_side`.)
- `allegiance_side` and `allegiance_conflict`: the allowed `side` and `conflict` values of `data/nation_allegiance.csv`.
