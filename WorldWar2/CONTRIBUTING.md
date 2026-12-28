# Contributing

Thank you for helping. This dataset is only useful if every row can be checked, so the rules are strict — but the path from a fork to a pull request is straightforward.

Work inside the `WorldWar2/` folder (the dataset, scripts and schema live there). Contributions are released under the same [CC BY-SA 4.0](../LICENSE) licence as the rest of the repository. Be kind: see the [code of conduct](CODE_OF_CONDUCT.md).

## Open a pull request

1. Fork [scottstarsman/UnitLocationData](https://github.com/scottstarsman/UnitLocationData) on GitHub, then clone your fork.
2. Keep your `main` up to date with the upstream repository, and cut a branch from it:
   ```bash
   git remote add upstream https://github.com/scottstarsman/UnitLocationData.git   # once
   git fetch upstream
   git checkout main
   git merge --ff-only upstream/main
   git checkout -b a-short-name-for-your-change
   ```
3. Add or edit rows under `WorldWar2/` (see the worked examples and the sections below). Unit-id patterns, including US Marine, Seabee and Japanese ground formations, are in [schema/README.md](schema/README.md#unit_id-pattern); never reuse an existing Army id such as `US-INF-001D` for a Marine division of the same number.
4. From `WorldWar2/`, regenerate the review sample if it is stale, rebuild, then run the full check set:
   ```bash
   python scripts/review_sample.py
   python scripts/build.py
   bash scripts/run_checks.sh
   git add data schema docs build
   ```
   `review_sample.py` must run *before* `build.py`: the manifest's source-tree hash includes the sample files. If citation counts change (the usual case when you add or edit claims), run both scripts a second time before `run_checks.sh`. Commit the data change and the regenerated `build/` files together. If `run_checks.sh` reports a problem, see [Run the checks](#run-the-checks).
5. Push the branch to your fork and open a pull request against `scottstarsman/UnitLocationData`, branch `main`. Use the [pull request checklist](#pull-request-checklist). CI will run a subset of the same checks on the pull request, including from forks.

If two open pull requests pick the same new identifiers, rebase onto the updated `main` and run `python scripts/renumber_new_ids.py` (dry-run, then `--apply`) so only the unpublished ids on this branch are remapped (see [Identifiers](#identifiers)). Maintainers may do that on merge.

## Rules

1. **Every row needs a source.** The claim's `source` column must hold at least one URL (separate several with ` | `). The coordinate source belongs to the place, not this column (see [Add a place](#add-a-place)). In `notes`, say what the source supports, and cite a page or chapter when you can. List the same sources in `reference_ids` (see [How to cite a new source](#how-to-cite-a-new-source)).
2. **Conflicting claims become separate rows.** If two sources disagree (date, place, commander, or anything else in the row), do not average or pick silently. Add one row per claim, give them the same `conflict_group_id` (next free `G###`), and set `claim_status`: one `preferred` and the others `alternate`, or all `disputed` if no source is better. Explain the disagreement in `notes` on each row.
3. **Never invent.** If a value is not in a source, write `unknown` (for text fields such as `commander`; for a parent that is not verified, leave `parent_unit_id` blank and record an `unknown` relationship) or leave the optional field blank. Do not guess numbers for `strength_json`. A gap is better than a plausible fabrication. A source that gives a landing *window* or a mid-month phrase ("between 29 August and 11 September", "by mid-October") is not a landing log: date the claim to the first or mid-window day, say so in `notes`, and keep `confidence` at 0.5 (or 0.3) unless a second source family agrees on a named action and calendar day. Do not invent a single-ship landing day.
4. **One row is one claim** about one unit on one date. Rows are event-based; do not add filler rows for quiet days.
5. **Use the vocabularies** in `schema/vocabularies.json`. If you need a new value (for example a new country code), add it there and in `schema/README.md` in the same pull request, with a one-line definition. Theater values already cover the main fronts; see [How to add a new theater](#how-to-add-a-new-theater) before inventing a code.
6. **Keep ids stable.** Once an id has been on `main` it is never reused or renumbered. New rows take the next free number (the highest id in use, including retired ids, plus one). Do not delete a claim to "fix" it: correct it, or add a conflicting claim. A claim that has to leave the data is retired in `data/retired_claims.csv`. A command relation that has to leave `data/command_relations.csv` (for example because its subject or higher unit moved to another unit record when a record was split; a relation id may not change its subject, higher unit or relationship) is retired in `data/retired_relations.csv` and re-entered under a new id, with its full old row in `docs/changelog.md`. A commander tenure that has to move to another unit record is retired the same way in `data/retired_tenures.csv`.
7. **Command, strength and wording** are spelled out in [docs/methodology.md](docs/methodology.md). In short: on a *claim*, `parent_unit_id` is the operational parent *on the row's date*; on `data/units.csv`, `parent_unit_id` is the fixed organic parent only (battle groups and combat commands) and is left blank for assignments such as a MAG under a wing or a ship under a Task Force. The standing or temporary parent goes in `data/command_relations.csv` as `assigned` (or `unspecified_subordination` when the source combines assigned and attached, as the CMH ETO-OB tables do — never turn that into `attached` without a source). `organic` is only for constituted components such as a battle group's own division. Do not write "attached" in `composing_text` or `engaged_note`; record the link as a command relation (or in `docs/deferred_relations.md` if the formation is not a unit of the table). A temporary link is `attached`, with `valid_from` and the claim's own statement in the `stated_*` columns of `data/command_relation_claims.csv`. A coordinate taken from another date needs `location_date` and `location_basis`. Every `personnel` figure needs a `scope`. One row describes one documented action, in the sources' words, with no inferred direction or result. `current_activity` is required (event type alone is not enough) and should stay at or under 120 characters; put further detail in `notes`.
8. **Licensing.** Do not copy text from copyrighted sources. Facts and short quotations with attribution are fine.
9. **Note labels are a closed set.** A sentence of `notes` that starts with `Label: ` must use a label from the vocabulary `note_label` (`Event date`, `Event definition`, `Location`, `Relationship`, `Coordinates`, and the others listed in [schema/README.md](schema/README.md), "Note labels"). Lead-ins that name a source (`CMH ETO-OB chronology:`, `Wikipedia:`) are ordinary prose. Do not start a sentence with `Reason:` — that is not a label. When you annotate an inferred or changed value, write the old value, the new value and the reason in ordinary prose (for example “because …”).
10. **Keep notes from copyrighted sources out of the repository.** Research notes or quote extracts stay private and are never committed. `.gitignore` already excludes `**/sources/*_notes.md`, `docs/sources/` and `private_notes/`. Cite the source by reference and page, with short quotes only.

## Sources and confidence

Prefer free, original-language sources (official histories, contemporary documents, published primary material) over later summaries. Wikipedia is useful for leads and coordinates, but **it is not a source family of its own** in the sense of "two families agree": every Wikipedia language counts as one family, and a Wikipedia page that summarises another work is not a second family next to that work.

Confidence is a 0–1 score for how well the sources support the date and the place, not a verdict on whether the event happened. Only five values are used; the full rubric is in [docs/methodology.md](docs/methodology.md):

| value | when to use it |
|---|---|
| 0.3 | A single source is enough to add a row, especially if the position is inferred or representative, or the date itself is approximate. A single source is also enough to create a unit. |
| 0.5 | An exact place with one secondary source, or an approximate place with one source family. A day-level date from one solid source often sits here when the place is exact. |
| 0.7 | An exact place with one authoritative source (for example a US Army official history), or an approximate place with two source families. The preferred claim of a conflict group is at most 0.7. |
| 0.9 | An exact place, and two independent source families agree. Alternate and disputed claims are at most 0.5, so they never reach 0.9. |
| 0.1 | Likely not correct: a source states a position that better-supported rows contradict. Only on an alternate or disputed claim of a conflict group; the note says why it is probably wrong and that it is kept to record what the source shows. |

A gazetteer or geocoder (Nominatim, Wikipedia coordinates) does not make a claim independently sourced. Open-ocean pins at a place of kind `sea_position` are capped at confidence 0.5 even when two source families agree; a named strait or enclosed battleground of kind `area` may reach 0.7.

On `data/units.csv`, the optional boolean `independent` marks a separate, independent or ad-hoc unit that has no standing organic parent in the dataset (for example a Marine Raider battalion or a named detachment). When `independent=true`, the validator does not warn about an attached claim that lacks a standing-parent entry. Leave the column blank (or `false`) when the unit has, or is expected to have, a standing parent. Details are in [schema/README.md](schema/README.md).

If you infer, extrapolate or change a value, say so in `notes`: the old value, the new value, and the reason (and record the same in the pull request or in `docs/changelog.md` when the change is structural). Do not leave an inferred start date or parent looking like a sourced fact.

## Identifiers

Public ids are unique, never reused, and not renumbered once they have been on `main`. New ids are the highest number already in use (including retired ids) plus one. Gaps left by an abandoned branch are skipped; nobody fills them later.

| Kind | Pattern | Next free |
|---|---|---|
| Claim | `C####` | `python scripts/check_claim_ids.py` |
| Mission | `MSN####` | `python scripts/check_mission_ids.py` |
| Person / tenure | `PE####` / `UC####` | `python scripts/check_commander_ids.py` |
| Reference | `R###` | `python scripts/build_references.py --add URL` assigns it |
| Command relation, place, reference, conflict group, TO&E, aircraft type, ship class, lineage | `CR####`, `PL####`, `R###`, `G###`, `TT####`, `UT####`, `AT###`, `SC###`, `UL###` | `python scripts/check_other_ids.py` (also prints the next free id of each, except lineage; `renumber_new_ids.py` covers `UL###`) |
| Operation | `OP-` plus upper-case words | Choose a unique name; never rename or reuse one |
| Loss or capture, unit strength, event | `LC####`, `STR####`, `EV####` | Next number after the highest id in `data/losses_and_captures.csv`, `data/unit_strength.csv` or `data/events.csv` |

`python scripts/check_claim_ids.py`, `check_mission_ids.py`, `check_commander_ids.py` and `check_other_ids.py` compare your branch with `origin/main`. `check_claim_ids.py` reads `build/all_claims.csv`, not the claim files, so its next-free claim id is only current after `python scripts/build.py`. `run_checks.sh` runs them when `origin/main` is available, and CI runs them on every pull request (including from forks) after fetching the base `main`. If two branches took the same new numbers, rebase onto the updated `main`: the id checks will fail until the unpublished ids on the second branch are remapped. Run `python scripts/renumber_new_ids.py` to see the mapping, then commit your work (the tree must be clean) and run `python scripts/renumber_new_ids.py --apply`. `--apply` remaps on a temporary copy, runs the id and foreign-key checks, and writes the files only if those checks pass; otherwise the work tree is left unchanged. It rewrites references in the new or changed rows, and in lines this branch adds to the changelog, docs and semantic tests. Ids already on `main` are never changed. Then run `python scripts/build.py` and commit `build/`. If this branch meant to add members to a conflict group that already exists on `main`, pass `--keep-group G###` so that group is not split.

**The identity of a claim is its `claim_id`.** A claim keeps its id when it is corrected. The combination `(unit_id, date, event_type)` is a guard against entering the same claim twice. A unit has at most one claim per date and event type, unless the sources disagree (put both rows in one conflict group) or the unit really did two actions of the same kind on the same day (list the pair with a reason in `data/claim_key_exceptions.csv`). The validator names both claim ids when this fails.

A claim that has to leave the data is removed from its file in the same change that adds a row to `data/retired_claims.csv`. Correct a wrong claim, or contradict it with a conflicting claim; do not retire it only because it is incomplete.

## Worked example

The rows below are a **teaching example**. They show the shape of a new unit, a place, a source, a command relation and a claim. **Do not add these rows to the dataset.** The identifiers (`Cxxxx`, `PLxxxx`, `Rxxxx`, `CRxxxx`, `IT-INF-EXAMD`) are not real and must not be copied. When you add a real unit, take the next free ids from the scripts above, and use the exact column headers already in the files (leave unused optional columns blank).

Suppose a source places an Italian infantry division at a named town in Sicily on 10 July 1943, under a named corps. The claim belongs in theater `mediterranean`, under the existing umbrella `OP-FRONT-MEDITERRANEAN` until a more specific Sicily operation exists.

1. **Source.** Add a reference (or reuse one that is already in `data/references_meta.csv`):

   ```bash
   python scripts/build_references.py --add https://example.example/official-history
   ```

   Then edit the new skeleton in `data/references_meta.csv`: `short_title`, `full_citation`, `source_type`, `publisher`, `license_or_status`, `used_for`. Keep `source_family` equal to an existing family when the work republishes one; otherwise leave the host name.

2. **Unit.** Append a row to `data/units.csv` (kept sorted by `unit_id`) and create an empty claim file with the standard header:

   - `unit_id`: `IT-INF-EXAMD` (nation code `IT`, type `INF`, a number, echelon letter `D` for division — see [schema/README.md](schema/README.md#unit_id-pattern))
   - `unit_name`, `nationality` `Italy` (the nation *name* from `data/nationalities.csv`, not the code `IT`), `echelon` `division`, `branch`, primary `theater` `mediterranean` (an optional `sub_theater` only when the vocabulary has a child of that theater), `domain` `ground`, `scope` left blank (blank means in-scope; do not write `in_scope`), `record_status` `active`
   - File: `data/claims/italy/IT-INF-EXAMD.csv`

   If the parent corps is not in the table yet, add it first as a `placeholder` unit (no claim file).

3. **Place.** If the town is not already in `data/places.csv`, append a place (`PLxxxx`), with coordinates from a gazetteer, `coord_reference_id` (often `R002` for Nominatim), `country` `IT`, and a `kind` of `point`.

4. **Command relation.** Add an interval to `data/command_relations.csv` (`CRxxxx`: subject `IT-INF-EXAMD`, higher unit the parent corps, `relationship` `assigned`, `valid_from` the sourced date, `valid_from_basis` as the source supports, `valid_to` blank if the end is not sourced, `end_unknown` `false` because this is a standing relation — see [Command-relation flags](#command-relation-flags)). Link it to the claim in `data/command_relation_claims.csv` (`relation_id`, `claim_id`, `seq` numbered per *claim* not per relation, `role`).

5. **Claim.** Add one row to the unit's claim file, sorted by `date` then `claim_id`. The important fields look like this (every other header column is present and may be blank):

   | field | example value |
   |---|---|
   | `claim_id` | `Cxxxx` (next free, not this token) |
   | `claim_status` | `preferred` |
   | `unit_id` | `IT-INF-EXAMD` |
   | `date` | `1943-07-10` |
   | `theater` | `mediterranean` (the theater of *this row*, which must match the operation; it may differ from the unit's primary theater) |
   | `nationality` / `unit_name` / `echelon` / `branch` | same as `data/units.csv` |
   | `parent_unit_id` | the corps, which must be the higher unit of a relation listed on this claim |
   | `place_id` / `latitude` / `longitude` | the place's id and its exact coordinates |
   | `location_represents` | `headquarters` or whatever the source actually describes |
   | `precision_km` | a radius the source supports, using only `1`, `3`, `5`, `10`, `25` or `50` (not `15` or other values) |
   | `operation_id` | `OP-FRONT-MEDITERRANEAN` |
   | `confidence` | `0.5` or `0.3` for a single source, following the rubric above |
   | `source` | the source URL |
   | `reference_ids` / `source_locator` | `Rxxxx` and a page, for example `Rxxxx: p. 12` |
   | `commander` | a named officer, or `unknown` (see [Named commanders](#named-commanders)) |
   | `event_type` / `current_activity` | only what the source says happened; `current_activity` is required and should stay at or under 120 characters |
   | `notes` | what the source supports, labelled where useful (`Event date:`, `Location:`, …) |

6. **Checks.** From `WorldWar2/`:

   ```bash
   python scripts/review_sample.py
   python scripts/build.py
   bash scripts/run_checks.sh
   ```

   Commit the new and edited files under `data/` together with the regenerated `build/` outputs. Then push and open the pull request.

### Pacific (Guadalcanal)

The same shape on another front, with the fields the Italy example leaves implicit. **These rows are also a teaching example and must not be added to the dataset.** Suppose official histories place a Seabee battalion and a Japanese infantry regiment on Guadalcanal in August 1942.

1. **Theater.** The claim's `theater` is `pacific` and, where the vocabulary has a child, `sub_theater` is `south_pacific`. Both must match the operation (`OP-CAMP-GUADALCANAL` already exists under `OP-FRONT-PACIFIC`). The unit row's primary theater may be the same.
2. **Seabee unit.** `unit_id` `US-NCB-EXAM` (not a real id; real Seabees ashore use `US-NCB-<nnn>`). `nationality` is the *name* `US` (the name and the unit-id code happen to be the same), `echelon` `battalion`, `domain` `ground`, `branch` `Navy`. `listing_source` is a short vocabulary token or blank, not a URL.
3. **Japanese regiment.** `unit_id` `JPN-INF-EXAM` (folder `data/claims/japan/`). `nationality` is the name `Japan`, not the code `JPN`. Infantry-regiment `echelon` is `regiment/battle_group`, not `regiment`. If a name would otherwise be the same as a unit already in the table, or the same as a `composing_text` entry on another nation's claim, disambiguate the *base* name (for example `IJA 16th Infantry Regiment`) or a trailing parenthesis (`16th Infantry Regiment (IJA)`). A trailing parenthesis is now a valid disambiguator across nations; it is still not enough to rely on the parenthesis alone if two units share the exact full name. Do not rewrite a published Western Front claim to make room for a new name.
4. **Composition and a higher-unit listing.** On a claim that lists subordinates which are themselves units of the table, put their ids in `composing_units`, joined by `"; "` (semicolon and space), and do not repeat those names in `composing_text`. A `listed_by_higher_unit` link on `data/command_relation_claims.csv` is the *higher* unit's claim, and that claim must list the subject in `composing_units` — `composing_text` is not enough. Do not write "attached" in `composing_text`.
5. **Checks and symbols.** A new unit *name* must also match a SIDC `name_pattern` in `data/sidc_function_map.csv` (first matching function rule wins). After `python scripts/build.py`, check `build/unit_symbols.csv`. A name that matches nothing becomes GZ99 and fails semantic scenario 338; add a more specific pattern rather than leaving it as an unspecified land unit. Then run the checks as in step 6 of the Italy example, with `review_sample.py` before `build.py`.

Western Front sources often name regiments only in `composing_text`. On a new front, if the cutoff is regiment or independent-battalion, those formations still need their own *unit* rows and claim files, not only a mention in a division's `composing_text`.

6. **Air and naval (Guadalcanal conventions, 26 November 2026).** Flying-unit positions are base claims (`location_represents=base`). Sorties go in `data/missions/<nationality>/<unit_id>.csv` and are not location claims. A mission is valid if the unit has a shore base claim in force that day, *or* (embarked carrier air, option b, 26 November 2026) the unit or its air-group parent has a preferred command relation in force that day to a carrier (`ship_type` `CV`/`CVL`/`CVE`) that has a non-alternate location claim on or before the mission date. Mission `mission_type` has no `interception`; use `fighter_sweep` (or another listed type). Mission `mission_target_category` has no `warship` or `transport_shipping`; use `port_or_shipping`. Pacific air and naval `unit_id` patterns (`US-MAW-`, `US-MAG-`, `US-VMF-`, `US-TF-` / `US-TG-`, `US-DESRON-`, `US-NAV-` for new US warships, `AUS-<ship_type>-<NAME>` for new Australian ships, `JPN-FLT-`, `JPN-AIRFLOT-`, `JPN-KOKUTAI-`, `JPN-DESRON-`, `JPN-CARDIV-` / `JPN-CRUDIV-` / `JPN-BATDIV-`) are in [schema/README.md](schema/README.md). A numbered US Task Force uses echelon `task_force` and `US-TF-`; a Task Group uses `task_group` and `US-TG-`, and may sit under a Task Force. Western Front Task Forces still stored as `US-TG-122` and the like remain `task_group` until a later pass. Existing Western Front ship ids (`US-CA-031`, `US-DD-<hull>`) are never reused or renamed; `US-CA-` is already also a coast-artillery regiment prefix. Do not reuse `US-FW-067` (the 67th Fighter Wing) for the 67th Fighter Squadron (`US-FS-067`). "Cactus Air Force" is a composite, not a unit id. Named straits and enclosed battlegrounds (Ironbottom Sound) are place kind `area` and may reach confidence 0.7; open-ocean coordinate-only pins are `sea_position` and stay capped at 0.5 even when two source families agree. Embarked carrier air uses option b: link the air group to the carrier and each squadron to the air group in `command_relations.csv`; do not copy the carrier's sea coordinates onto the air units; add a land `base` claim only when official sources date a shore detachment. Carrier air group and squadron ids (`US-CVG-`, `US-VF-`, `US-VB-`, `US-VS-`, `US-VT-`) are in [schema/README.md](schema/README.md). `US-VB-<nnn>` is also the prefix of the existing FAW-7 patrol-bomber squadrons (`US-VB-103` and the rest), which are not carrier squadrons.

7. **Contributor traps (air, naval and JACAR, 26 November 2026).** These are easy to miss on a new front.

   - Leave `scope` blank on an in-scope unit in `data/units.csv`. Blank means in-scope. Writing `in_scope` (or any other non-blank value) is treated as a live out-of-scope mark and fails the checks.
   - An `active` unit must have a claim file; a `placeholder` must not. A command relation needs at least one row in `data/command_relation_claims.csv`.
   - Every URL in a claim's `source` must already appear in `data/references_meta.csv`, character-for-character, including a trailing slash.
   - `source_locator` is `R###: text` parts joined by `; `. Do not repeat the same `R###` as separate parts; combine the pages under one `R###:`. A part may not itself contain a semicolon.
   - A claim file must stay sorted by `date`, then `claim_id`.
   - The first claims at a new gazetteer place must include that place's `coord_reference_id` in `reference_ids`.
   - A claim's `sub_theater` must match its operation. `location_basis` has no `source_text`; use `documented_on_date` or another listed value.
   - ONI Combat Narratives, Cressman and DANFS are one source family (`us_navy_nhhc`). Craven & Cate and Maurer are one USAAF official family. CombinedFleet.com is a finding aid into JACAR, not a second family for confidence 0.7. Two JACAR items are still one family (`jacar`).
   - A JACAR parent catalog title can misdescribe a child item; use the item's own title page. A lift-force or battle-force table is not automatically an organic assignment.
   - Named `commander` values need a person, a tenure and a `unit_commander_claims` link; otherwise use `unknown`. The tenure `role` is `commander` or `embarked_commander` (or another listed `commander_role`), not `commanding_officer`. On `unit_commander_claims`, the role is `asserts_start`, `asserts_end` or `observed_during`; `asserts_start_and_end` is a *command-relation* role only. Two commander-claim rows cannot share the same `tenure_id` and `claim_id`.
   - When a lineage row links two units, each unit's `unit_note` must name the other unit's id.
   - `relation_end_basis` (and `valid_to_basis`) has no `claim_date`; use `narrative` or another listed value. For a temporary relation whose end is not sourced, `end_unknown` is `true` with `valid_to_basis` `open_at_last_claim` or `inferred_from_next_claim`.

## Add a claim to an existing unit

1. Open `data/claims/<nationality>/<unit_id>.csv`. If two formations carried the same number (a namesake set such as `GER-INF-016D` of 1944 and `GER-INF-016D39` of 1939-40), pick the file with `python3 scripts/unit_resolve.py <unit or base id> <claim date>`, which prints the record whose life covers the date; a row dated outside its unit's life is a validator error when the unit has a namesake ([docs/methodology.md](docs/methodology.md#namesake-units)).
2. Add a row with the next free `claim_id`, all columns filled as described in [schema/README.md](schema/README.md), and insert it in order (sorted by `date`, then `claim_id`).
3. Place: find the place in `data/places.csv` (search the name and the `alt_names`) and put its `place_id` in the row; put the claim-specific words ("vicinity", "division HQ") in `location_qualifier`, not in a new name. Use the place's `latitude` and `longitude` exactly. If the place is not in the table, add it (see below). Never write a free-text place name in a claim.
4. Run `bash scripts/run_checks.sh`, then `python scripts/build.py`. Commit both the data change and the regenerated `build/` files.

## Losses and captures, unit strength, and events

Three tables added on 22 December 2026 hold information that is not a unit location. They were created with headers only. A row in any of them is not a location claim and does not change the claims, the command relations or the who_controls grid.

- `data/losses_and_captures.csv`: reported figures for prisoners, killed, wounded, missing, and captured or destroyed equipment. Ids are `LC0001` onward. Columns: `loss_id`, `date`, `place_id`, `reporting_unit_id`, `subject_unit_id`, `category`, `count`, `source_perspective`, `reference_ids`, `source_locator`, `note`.
- `data/unit_strength.csv`: sourced strength for a unit on a date, even when there is no location claim for that date. Ids are `STR0001` onward. Columns: `strength_id`, `unit_id`, `as_of`, `personnel`, `equipment_json`, `basis`, `scope`, `source_perspective`, `reference_ids`, `source_locator`. Give `scope` whenever `personnel` is given.
- `data/events.csv`: dated events that are not unit locations, such as sabotage, bridge demolitions, air raids and resistance actions. Ids are `EV0001` onward. Columns: `event_id`, `date`, `time`, `event_kind`, `place_id`, `actor`, `target`, `result`, `reference_ids`, `source_locator`.

Use the next free id of that table, cite at least one reference on each row, and sort rows by date and then id. Column meanings and allowed values are in [schema/README.md](schema/README.md). Run `bash scripts/run_checks.sh` and `python scripts/build.py`, and commit the regenerated `build/` files.

## Optional claim columns for time, identification, strength and source perspective

Claim files end with `source_perspective`, `time_of_day`, `identification_basis` and `reported_strength_status`. Leave any of them blank when the source does not give the value.

- `source_perspective`: `own_side_record` or `opposing_side_intelligence`.
- `time_of_day`: 24-hour `HH:MM`.
- `identification_basis`: `prisoners`, `captured_documents`, `observation`, `signals_intercept`, `own_records` or `other`.
- `reported_strength_status`: `full`, `reduced`, `heavily_depleted` or `destroyed`. This is the stored column. `strength_status` remains the derived column in `build/all_claims.csv`.

## Add a place

1. Append a row to `data/places.csv` with the next free `place_id` (`PL####`, sorted; ids are never reused). `name` is the canonical name, unique ignoring case ("Name, administrative area" for a settlement); other spellings go in `alt_names` separated by `; ` (an alias must not be another place's name).
2. `kind`: `point` for a named settlement or site; `area` for a named area, sector, beach, zone, bridgehead, or named strait or enclosed battleground (Ironbottom Sound); `line` for a front, axis or route; `sea_position` for an open-ocean point that is not a named body of water (claims there cannot exceed confidence 0.5). A sector represented by the centre of a town is its own place, not an alias of the town.
3. `latitude` and `longitude` are the point every claim at the place uses. Read them from the coordinate service and set `coord_reference_id` to it (`R001` Wikipedia article coordinates, `R002` OpenStreetMap Nominatim) with the article or query in `coord_source_note`. A point worked out by hand has a blank `coord_reference_id` and says how in `coord_source_note`. `country` and `region` come from where the point lies (vocabulary `country`; add a code there when you add a place in a new country).
4. A claim whose own point differs from the place's keeps its point and gives the reason in `coord_override`. The validator requires the point to equal the place's exactly when `coord_override` is blank, and to be within 5 km when it is set. Farther than that is a different place.
5. Run `python scripts/validate.py` and `python scripts/check_coordinates.py` (its `--duplicates` option lists point-places within 1 km of each other), then `python scripts/build.py`.

## Add a new unit

Flak units and coastal artillery are domain `ground` whatever service owned them (Luftwaffe flak, Kriegsmarine coastal batteries); the `branch` column records the service. Use `air` only for flying units and air commands, and `naval` only for ships and naval commands. Air and naval id patterns, echelons and class/type tables are in [schema/README.md](schema/README.md) and [docs/air_naval_pilot.md](docs/air_naval_pilot.md) section 8.

A claim for a unit outside the current surveyed focus (any domain, front or period) is still recorded when a source gives it. It follows every normal claim rule and stays in the unified `build/` files. In this release leave `scope` blank on every unit (blank means in-scope). Incidental other-front rows are distinguished by the claim's `theater` (and sometimes `operation_id`), not by marking the unit `out_of_scope` or by writing `in_scope` in `data/units.csv`. A later pass may mark a unit `out_of_scope` if the unit itself lies outside the surveyed set; the who_controls grid still defaults to in-scope ground subjects. Coverage figures for incidental rows should be labelled incidental, not surveyed.

Resistance groups, partisan bands and other irregular forces get unit entries only once they are organised into formal military units with a command chain. Loose cells and networks are not entered as units. Formal units still follow the small-unit rule in [schema/README.md](schema/README.md) (units below regiment size need a traced parent).

1. Add a row to `data/units.csv` (kept sorted by `unit_id`). Choose the `unit_id` as `NATION-TYPE-NUMBER+ECHELONLETTER`, for example `US-INF-029D` (see [schema/README.md](schema/README.md#unit_id-pattern)). Regiments, battle groups and battalions have no echelon letter. The validator rejects an id that ends in an echelon letter that does not match the echelon. For a battle group use `NATION-KG-NAME` (for example `GER-KG-FREY`), `echelon` `regiment/battle_group`, and set `parent_unit_id` to its parent division (the organic parent). US Marine and Japanese ground ids, Seabees, and named Japanese detachments have their own type tokens in [schema/README.md](schema/README.md#unit_id-pattern) (for example `US-MAR-001D`, `JPN-DET-ICHIKI`, `US-NCB-006`). Never reuse an existing Army id such as `US-INF-001D` for a Marine division of the same number. Search `units.csv` first; if a matching headquarters already exists as a placeholder (for example `US-COR-014C` XIV Corps), promote it rather than inventing a second id.
2. If the unit has claims, set `record_status` to `active` and create `data/claims/<nationality>/<unit_id>.csv` with the exact header used by the other files. If the unit already exists as a placeholder, create the claim file and run `python scripts/promote_placeholders.py`. If the unit exists only so others can point to it, set `record_status` to `placeholder`, create no file, and add `formed_date` only if a source states it.
3. Parents: a claim's `parent_unit_id` must be a unit in `units.csv` (blank for a top-level headquarters, or when no parent was verified: then the claim lists one `unknown` relation — a row of `data/command_relations.csv` with a blank `higher_unit_id` and a note). It must be the higher unit of one of the relations the claim lists. Command relations are rows of `data/command_relations.csv`, linked to the claim by `data/command_relation_claims.csv`. The formation's name comes from `units.csv`. A claim file has no `command_relationships` column; `build/all_claims.csv` rebuilds it. If a parent formation is not in the table yet, add it as a placeholder first.
4. On every claim row, `unit_name`, `nationality`, `echelon` and `branch` must equal the values in `units.csv`. `nationality` must be the `name` of a row of `data/nationalities.csv` (for example `Japan`, not the code `JPN`; `US` happens to be both). Add a new nation to that table first, with its unit-id code and adjective, and its dated sides in `data/nation_allegiance.csv`. Infantry-regiment `echelon` is `regiment/battle_group`, not `regiment`. `listing_source` on the unit row is a short vocabulary token (`source_token`) or blank, not a URL. After you add a unit, run `python scripts/build.py` and confirm `build/unit_symbols.csv` has a 20-digit SIDC; extend `data/sidc_function_map.csv` if the name falls through to GZ99 or matches the wrong pattern (first function rule wins). **`theater` is per claim:** it is the front of that row's place and date, and it must equal the `theater` of the row's `operation_id`. It may differ from the unit's primary `theater` in `units.csv`.
5. Add a claim row (above) and run the checks.

## Named commanders, staff appointments and person activities

A named `commander` on a claim needs three rows, not just the text on the claim: a person in `data/people.csv` (`PE####`), a tenure in `data/unit_commanders.csv` (`UC####`), and a link in `data/unit_commander_claims.csv` (`tenure_id`, `claim_id`, `role`). When a source names a commander on a date with no place (so no location claim can be entered), the tenure may omit the claim link and instead cite its source and page in `source_locator` (naming at least one reference in `reference_ids`). Deputy commanders stay in `data/unit_commanders.csv` (`role` = `deputy_commander`).

For staff officers (chief of staff, Ia, Ic, adjutant, HQ commandant, liaison, etc.), add a row to `data/staff_appointments.csv` (`SA####`) with `reference_ids` and `source_locator`. For dated wartime acts (captured, wounded, decorated, interrogated, observed) or postwar writings (books, memoirs), add a row to `data/person_activities.csv` (`PA####`). When two mentions may or may not be the same person, keep separate `data/people.csv` rows and link them in `data/person_identity_links.csv`. Enter a person when they hold a command or staff role, hold field-officer rank or above, appear in two or more sources, or performed a notable act; ordinary soldiers stay in private page notes, and how to handle ordinary soldiers' names from interrogation reports will be decided before publication. Leaving `commander` blank is an error. `unknown` is allowed when the source does not name the officer. Do not link an `unknown` commander to a person, except as `asserts_end` on a sourced vacancy (see [schema/README.md](schema/README.md)). The tenure `role` is `commander` or `embarked_commander` (or another listed `commander_role`), not `commanding_officer`. On `data/unit_commander_claims.csv`, `role` is `asserts_start`, `asserts_end` or `observed_during`; `asserts_start_and_end` belongs only on a command-relation claim. Two commander-claim rows cannot share the same `tenure_id` and `claim_id`. A name on a date without appointment or relief language is known-in-command on that date, not a take-command date.

## Command-relation flags

Use this box with the worked examples. The full rules are in [schema/README.md](schema/README.md) (command relations) and [docs/methodology.md](docs/methodology.md).

- **Standing vs temporary.** `organic`, `assigned`, `unspecified_subordination` and `unknown` are standing. `attached`, `operational_control` and the other task relationships are temporary.
- **`end_unknown`.** True only for a *temporary* relation whose `valid_to_basis` is `open_at_last_claim` or `inferred_from_next_claim`. Standing relations stay `end_unknown` `false` even when they are still open. A missing end on a standing relation is not a gap.
- **Closing an inferred end.** A closed `inferred` (or `inferred_from_next_claim`) end needs `stated_effective_to` on a linked claim. Adding a small event claim for the end, and linking it with `asserts_end`, is cleaner than annotating only the start claim.
- **A CRC row is required.** Every command relation needs at least one row in `data/command_relation_claims.csv`. `seq` is numbered per `claim_id` (the claim's list), not per relation. `valid_to_basis` / `stated_effective_to_basis` follow vocabulary `relation_end_basis` (there is no `claim_date`).
- **`listed_by_higher_unit`.** This link belongs to the *higher* unit's claim. That claim must list the subject in `composing_units` (ids joined by `"; "`). `composing_text` is not enough, must not repeat a unit name that has an id, and must not use the word "attached".


## Add an operation

1. Check `data/operations.csv` first: the operation may exist under another name (`alt_names`) or as a parent you can use.
2. Add a row (kept sorted by `operation_id`). `operation_id` is `OP-` plus upper-case words and is never renamed or reused. Set `op_type`, the `parent_operation_id` (the smallest enclosing row: a battle goes under its operation, an operation under its campaign; leave blank for a row that spans two campaigns, such as Lorraine), inclusive `start_date` and `end_date`, `date_basis`, `theater`, and `nationality_scope`. `nationality_scope` is a `name` from `data/nationalities.csv` (for example `Germany`, `Allied`) or `All`. A German codename is its own row with scope `Germany`.
3. Cite where the dates come from in `reference_ids` (add the URL with `python scripts/build_references.py --add URL`, then edit the skeleton). Use official campaign dates or an official history for `date_basis` where one exists. Where sources disagree on a boundary, pick one, say so in `notes` and cite both. A row with no source needs a note saying why (`date_basis derived`).
4. If the dates fall outside the parent's, fill `parent_date_exception` with the reason. Add non-parent links to `data/operation_relations.csv` (`follows`, `concurrent_with`, `supports`, `succeeded_by`, `related`).
5. Point claims at the new row. A claim dated just outside the operation's dates that you want to keep goes in `data/operation_exceptions.csv` with a reason. Naval sortie, approach and withdrawal claims whose date falls outside a battle's date window are tagged to the parent campaign instead (for example `OP-CAMP-GUADALCANAL` rather than `OP-NAVAL-GUADALCANAL` for an 11 November 1942 Shortland sortie), not listed as exceptions on the battle.
6. Run the checks and commit the data and the regenerated `build/` files. Only add operations that a claim needs, plus their parent chain.

## How to add a new theater

The surveyed focus of this release is the Western Front, 6 June 1944 to 8 May 1945, but other fronts are welcome. The two-level list of theaters and sub-theaters, with bounding boxes, date floors and official equivalents, is [`schema/theaters.json`](schema/theaters.json), described in [docs/theaters.md](docs/theaters.md). **Do not invent a new code until you have checked that list.** Most new work uses an existing theater (and, if it helps, a sub-theater) rather than adding a code.

**Theater and sub-theater fields.** Each claim row has its own required `theater`: the front or rear area where the unit was on that date. The unit table also has a `theater`, which is the unit's primary theater (a single code, or pipe-separated codes from the theater vocabulary when the unit served in more than one theater, for example `western_europe|pacific`) and may differ from a given claim. Claim and operation `theater` remain a single code. The claim's `operation_id` must have the same `theater` as the claim (the validator errors otherwise). An optional `sub_theater` names a child of that theater (for example `italy` under `mediterranean`). Existing rows may leave it blank. If both the claim and the operation set `sub_theater`, they must be equal; a claim may fill in a sub-theater when the holding umbrella does not have one.

**Current top-level theaters:** `western_europe`, `mediterranean`, `eastern_front`, `pacific`, `cbi`, `atlantic`, `arctic`, `home_front`, `other`. Four older codes remain valid in the `theater` column because they are already used in published rows; they are now classified as sub-theaters: `north_africa` (parent `mediterranean`), `balkans` (parent `mediterranean`), `scandinavia` (parent `arctic`), `home_germany` (parent `home_front`). New rows may keep those legacy values, or use the parent theater plus `sub_theater`. Use `other` only when nothing else fits, and explain in `notes`. The full child list is in [docs/theaters.md](docs/theaters.md).

**Holding umbrellas** (operations of type `umbrella`, `date_basis` `derived`) give a home to claims that are not yet under a named campaign:

- `OP-PRE-INVASION` and `OP-POST-SURRENDER` are `western_europe` only.
- Other fronts: `OP-FRONT-EASTERN`, `OP-FRONT-MEDITERRANEAN`, `OP-FRONT-BALKANS`, `OP-FRONT-SCANDINAVIA`, `OP-FRONT-NORTH-AFRICA`, `OP-HOME-GERMANY`, `OP-FRONT-PACIFIC`, `OP-FRONT-CBI`, `OP-FRONT-ATLANTIC`, `OP-FRONT-ARCTIC`, `OP-FRONT-HOME`, `OP-FRONT-OTHER`.

A child operation keeps its parent's theater. Official campaign streamers in this release are Western Front campaigns; rows of other theaters do not need one.

**If you need a new sub-theater** (for example a named island group that is not already in the list): add it to `schema/theaters.json` with `level` `sub_theater`, its parent, a loose bounding box, a date floor, an official span and a cited source, and add the same code to the `sub_theater` vocabulary in `schema/vocabularies.json` and a one-line definition in `schema/README.md`. Do not put a new sub-theater code in the `theater` column.

**If you need a new top-level theater** (rare): do the same with `level` `theater` and `allowed_as_theater` true, add the code to the `theater` vocabulary, add a holding umbrella `OP-FRONT-…` in `data/operations.csv` in the same pull request, and add any new nation or country codes you actually use. Open an issue with the new-theater form first if you can.

**Identifiers** are global, not per theater: take the next free `C####`, `PL####`, `CR####` and so on, as in [Identifiers](#identifiers). There is no theater-specific number range. If your pull request lands after another that used the same new numbers, maintainers may renumber your unpublished ids. Search `units.csv` before inventing a `unit_id`; if two pull requests propose the same unpublished unit id, the later one changes it.

**Date floors** are per theater, from `schema/theaters.json`. The global earliest date is 7 July 1937 (China / CBI, the Marco Polo Bridge incident). Most European theaters accept claims from 1 September 1939; `atlantic` from 3 September 1939; `pacific` from 1 July 1941 (so pre-Pearl Harbor garrison rows are allowed). A China row dated 7 July 1937 is accepted; a Western Europe row on that date is an error.

**Checks and tests.** `scripts/check_coordinates.py` uses the bounding boxes in `schema/theaters.json`, including `atlantic` and `other` and both sides of the Pacific antimeridian. A mid-Atlantic point in theater `atlantic` is expected and is not treated as a typo. A known, sourced exception still goes in `data/coordinate_exceptions.csv`. `scripts/semantic_tests.py` pins the expected answers for many existing units; adding a new theater's rows should not fail it unless you also change a unit those tests already cover. If you change such a unit on purpose, change the expectation in the same commit and say why.

## How to cite a new source

1. Put its URL in the claim's `source` (` | ` between URLs) and say in `notes` what it supports.
2. Find its row in `data/references.csv` (search the URL). If it has none, add one: `python scripts/build_references.py --add URL` appends a skeleton row to `data/references_meta.csv` with the next `R###` id and a `source_family`. Edit the skeleton as in the worked example. Every URL in a claim's `source` (and in `formed_date_source`) must already appear in `references_meta.csv`, character-for-character, including a trailing slash. For HyperWar, cite the work's *index* URL in `source` (use `www.ibiblio.org`, not the `ibiblio.org` host) and put the chapter in `source_locator`. A chapter-level URL is a new citation and will fail unless you seed it.
3. Add the id to the claim's `reference_ids` (`R398;R407`). If the source gives a page, chapter or section, add it to `source_locator` (`R398: p. 285, 289`). The locator is one or more `R###: text` parts joined by `; ` and a part may not itself contain a semicolon. Do not repeat the same `R###` as separate parts; combine the pages under one `R###:`. A page in the URL fragment (`#page285`) is not enough on its own.
4. If the source supports one part of the claim only (the date, the place, the command relationship, a strength figure), add a row to `data/claim_reference_roles.csv`. Leave it out when the source supports the claim as a whole. Do not add a row for a coordinate service (`R001`, `R002`): its `location` role is derived.
5. A claim at `confidence` 0.9 needs references from at least two source families. The validator ignores `gazetteer_geocoder` references when it counts families.
6. Run the checks, then `python scripts/build.py`.

## Run the checks

From `WorldWar2/`, regenerate generated files first if you changed data, then run the one-command set:

```bash
python scripts/review_sample.py
python scripts/build.py
bash scripts/run_checks.sh
```

`run_checks.sh` is read-only aside from writing to `/tmp`. It stops with `CHECKS FAILED` and a list of steps if something is wrong, or prints `ALL CHECKS PASSED`. Run `review_sample.py` *before* `build.py`: the review sample is part of the source-tree hash in `build/manifest.json`. If citation counts change, run both scripts a second time (then `python scripts/build.py --check`) before committing `build/`. If you rebuild first and then refresh the sample, `--check` and CI will see a one-line change in the manifest.

| Step | What it does | If it fails |
|---|---|---|
| `python scripts/validate.py` | Schema, vocabularies, foreign keys, claim identity, sources, operations, and many consistency rules. Errors fail the check. `WARNING` lines are prompts to re-check a row, not automatic failures. Some warnings are already open on `main`; do not add a new warning for a row you touched unless the pull request explains why. | Read the `ERROR` line: it usually names the file, the id and what to fix (for example two claims with the same unit, date and event type). |
| `python scripts/check_json_fields.py` | JSON-in-cell fields (`strength_json` and others) match the schemas in `schema/json/`. | Fix the JSON in that cell so it matches the schema. |
| `python scripts/semantic_tests.py` | Pins expected answers of `who_controls.py` and other fixtures for a large set of existing units (not just a handful of scenarios). Fails CI. | If you did not mean to change that unit, revert the accidental edit. If you changed it on purpose, update the expectation in the same commit and say why. |
| `python scripts/build.py --check` | The committed `build/` files match a fresh build, including the source-tree hash in `build/manifest.json`. | Run `python scripts/review_sample.py` if the sample is stale, then `python scripts/build.py`, and commit the result (including `docs/coverage.md` and `data/references.csv` when they change). |
| `python scripts/build_references.py --check` | Reference rows are complete and consistent. | Fill the missing citation fields, or add the reference the claim cites. |
| `python scripts/review_sample.py --check` | The committed review sample is up to date. | Regenerate it as the script says, then run `python scripts/build.py` and commit both. |
| `python scripts/check_coordinates.py` | Offline coordinate sanity (theater bounding box, speed, and others). Warnings only; it does not fail `run_checks.sh` on warnings. | Re-check the point or date. A known, sourced exception goes in `data/coordinate_exceptions.csv` with a reason. `--geocode` (network) is optional and should not be run in CI. |
| `python scripts/audit_command_location.py` and `python scripts/audit_temporal_relationships.py` | Read-only review prompts (command patterns, overlaps, undated transfers). | A finding is a prompt, not an error. In the pull request, say which findings on rows you touched are real and which are expected. |
| `python scripts/check_claim_ids.py`, `check_mission_ids.py`, `check_commander_ids.py`, `check_other_ids.py` | Ids (claims, missions, people, tenures, command relations, places, references, conflict groups, TO&E, aircraft types, ship classes) were not reused or dropped since `origin/main`. Skipped if `origin/main` is not available. They also print the next free ids. `check_claim_ids.py` reads `build/all_claims.csv`, so its next-free claim id is only current after a build. | You dropped or reused a published id: restore or retire it. If the only problem is a collision with `main`, rebase onto the updated `main` and run `python scripts/renumber_new_ids.py` (then `--apply`), or take unused ids by hand. |

After the script passes, commit `build/` if you regenerated it. The standing `who_controls` grid (see [docs/methodology.md](docs/methodology.md#who_controls-grid)) is a Western Front week grid, 5 June 1944 to 8 May 1945; a Pacific (or other-front) increment is not grid-checked on campaign dates. Optional, needs network: `python scripts/build_references.py --check-links` re-checks reference URLs (then run `build.py` again).

GitHub Actions runs on every pull request, including from forks (`validate.py`, `check_json_fields.py`, `build.py --check`, `semantic_tests.py`, and the id-collision checks against the pull request's base `main`; coordinate and temporal audits run but do not fail the job). The workflow uses the `pull_request` event, a read-only token and no secrets. Please still run `bash scripts/run_checks.sh` locally when you can, so you see a failure before you push.

## Per-row review checklist

Use this for every new row, and for each row in a spot check (the reviewer should check against a source the author did not use). Answer each point from the source, not from the existing row.

1. **Date.** Does the source put this unit at this place and in this action on this date (not the day before or after, not the day an order was given or a transfer took effect)?
2. **Place.** Is the point the place the source names, within `precision_km`? If it stands for a line, sector or route, is it a midpoint with a radius that covers it? Is `location_represents` honest (headquarters, main body, front-line point, objective, …)?
3. **Action.** Does `current_activity` say only what the source says (no inferred direction, aim or result)? Is it one action?
4. **Opponent.** Is every unit in `engaged_with` placed in this fight by a source? Use unit ids; a named unit that is not in `data/units.csv` is added there as a placeholder first. Formations that cannot be a unit go in `engaged_note`.
5. **Parent and relationships.** Is `parent_unit_id` the operational parent on this date? Is the standing parent listed as `assigned`, `unspecified_subordination` or `unknown` (not `organic` for a division, corps or army under a higher headquarters)?
5a. **Location and date.** Is the coordinate documented for the row's date? If it comes from a list dated otherwise, are `location_date` and `location_basis` set? Do the rows of a conflict group describe the same event?
6. **Strength.** Does each figure cover what `scope` says? Are conflicting figures from other sources noted?
7. **Source, confidence and conflicts.** Does every cited source support this row? Does `confidence` follow the rubric? If a source disagrees, is it a conflict group?
8. **Record the result.** Note what was checked, what changed (old value, new value, reason) and what was left alone and why, in the pull request. Change only what a source supports.

A second person should check 15 rows, or 10% of a large batch, chosen by risk as described in `docs/methodology.md`.

## Pull request checklist

- [ ] Every new or changed row has a source URL and a `notes` entry saying what the source supports.
- [ ] Conflicting information is kept as separate rows with a shared `conflict_group_id`; exactly one `preferred` or all `disputed`.
- [ ] Nothing is invented; unknowns are `unknown` or blank. Inferred or changed values give the old value, the new value and the reason.
- [ ] New ids are unique and follow the highest id in use (including retired ids); none were reused; a removed claim has a row in `data/retired_claims.csv`; `python scripts/check_claim_ids.py` passes.
- [ ] No new row repeats a unit's date and event type unless it is in a conflict group with the existing claim or listed with a reason in `data/claim_key_exceptions.csv`.
- [ ] Every sentence of `notes` that starts with `Label: ` uses a label of the vocabulary `note_label`.
- [ ] New units are in `data/units.csv` and the file name matches `unit_id`. Claim `theater` matches the row's operation (and may differ from the unit's primary theater).
- [ ] `bash scripts/run_checks.sh` passes, and any `WARNING` lines for rows you touched are fixed or explained in `notes` or the pull request.
- [ ] The command-location and temporal audits were looked at for new or changed rows (a finding is a prompt; say in the pull request which are real).
- [ ] Every new row has an `operation_id` that exists in `data/operations.csv`. A new operation has dates, a source or a note, and a reference row.
- [ ] Every new source URL has a row in `data/references_meta.csv`, and every new row lists its references in `reference_ids`.
- [ ] `python scripts/review_sample.py` was run if the sample was stale, then `python scripts/build.py`, and the `build/` changes are committed.
- [ ] New vocabulary values (if any) are documented in `schema/vocabularies.json` and `schema/README.md`.
- [ ] Confidence and precision follow the rubric above and in `docs/methodology.md`.
