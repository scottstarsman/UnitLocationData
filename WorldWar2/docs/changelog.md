## 30 December 2026 — Playfair vol. I naval and air claims, side of the Vichy ships from 25 June 1940 (branch playfair-vol1-naval-air)

- `data/unit_allegiance_overrides.csv`: nine new rows, one for each Vichy unit of this branch (`VIC-AV-COMMANDANT-TESTE`, `VIC-BB-BRETAGNE`, `VIC-BB-JEAN-BART`, `VIC-BB-PROVENCE`, `VIC-BB-RICHELIEU`, `VIC-BC-DUNKERQUE`, `VIC-BC-STRASBOURG`, `VIC-DD-MOGADOR`, `VIC-FORCE-X`): side `neutral`, 1940-06-25 to 1940-07-09, citing R2371. Side old value none, new value neutral for those days. Reason: the Vichy allegiance row starts on 10 July 1940, so the eleven Vichy claims dated 3-8 July 1940 had no side, and the symbol check (scenario 338) failed. The side is carried back to 25 June 1940, the date Scott gave for French ships becoming Vichy. The published Vichy allegiance row is unchanged.

## 30 December 2026 — Playfair vol. I naval and air claims, the four ships left out (branch playfair-vol1-naval-air)

Scott, 30 Dec 2026, 4:58 PM ET: enter Richelieu at Dakar, Jean Bart at Casablanca, Furious at Takoradi and the repair ship Resource, and add those places.

**Places.** `PL7267` Dakar (Senegal), `PL7268` Casablanca (Morocco), `PL7269` Takoradi (Gold Coast), `PL7270` Gabbary, Alexandria (Egypt). Old value none. Coordinates are approximate, from the modern settlement or feature.

**Vocabulary.** `schema/vocabularies.json` country: added `SN` Senegal and `GH` Ghana, the modern countries of Dakar and Takoradi. Old value none. Reason: the schema allows a country code to be added when a new place needs one.

**Units.** New, all scope `out_of_scope`: `FR-BB-RICHELIEU` (France), `VIC-BB-RICHELIEU` (Vichy France), `VIC-BB-JEAN-BART` (Vichy France), `UK-CV-FURIOUS`, `UK-AUX-RESOURCE` (auxiliary, no ship_type).

**Claims.** `C22231`-`C22235`.
- `C22231` FR-BB-RICHELIEU, 18 June 1940, Casablanca (p. 130), nationality France, because the date is before 25 June 1940.
- `C22232` VIC-BB-RICHELIEU, 8 July 1940, Dakar, damaged by Hermes aircraft (p. 137), nationality Vichy France.
- `C22233` VIC-BB-JEAN-BART, Casablanca, left alone (p. 137), nationality Vichy France. Date entered as 1940-07-06, inferred: old value none; reason: the sentence follows the 6 July attack on Dunkerque and comes before the 7-8 July action at Dakar, and gives no date of its own. The 19 June sailing from St Nazaire (p. 130) is not entered: the notes give no destination for it.
- `C22234` UK-CV-FURIOUS, Takoradi (p. 232). Date entered as 1940-12-01, inferred: old value none; reason: no day is given for the arrival at Takoradi, only that the Hurricanes arrived in Egypt from about 2 December. Location caveat: that Furious itself reached Takoradi is inferred. Confidence 0.3. The later consignments (pp. 253, 324) are plans or give no place for Furious.
- `C22235` UK-AUX-RESOURCE, Gabbary, Alexandria (p. 75). Date entered as 1939-09-03, inferred: old value none; reason: the page gives no date, and the passage describes the base at the outbreak of war. Location caveat: the page names Resource and Gabbary dock together; that Resource was at Gabbary is inferred. Confidence 0.3.

**Richelieu and the Vichy rule.** Richelieu has one claim before 25 June 1940 and one after. Unit nationality is static and a claim's nationality must equal its unit's, so the ship has two records: `FR-BB-RICHELIEU` for the June claim and `VIC-BB-RICHELIEU` for the July claim. Each unit note names the other record. No lineage row was added, because the lineage kinds describe redesignation, reconstitution or absorption, not a change of allegiance.

**Relations.** `CR5539` FR-BB-RICHELIEU to FR-NAVY; `CR5540` VIC-BB-RICHELIEU to FR-NAVY; `CR5541` VIC-BB-JEAN-BART to FR-NAVY; `CR5542` UK-AUX-RESOURCE to UK-MEDFLEET; each assigned from the claim date, with an evidence link. Furious gets no relation: the notes do not say which command it served under on the ferry trips.

## 30 December 2026 — Playfair vol. I naval and air claims, French ships after the armistice as Vichy (branch playfair-vol1-naval-air)

Scott, 30 Dec 2026, 4:58 PM ET: French ships become Vichy once France falls, from 25 June 1940, when the armistice took effect; claims before that stay France; ships that went to the British or Free French are not called Vichy.

**Model.** Unit nationality is a single static value, and a claim's nationality must equal its unit's, so a nationality cannot change by date within one unit. The dated mechanism in the data, `data/unit_allegiance_overrides.csv`, changes only the side, not the nationality. The choice made: a French ship whose claims are all dated after 25 June 1940, and which the notes do not show joining the British or Free French, is renamed with the `VIC` prefix and given nationality `Vichy France`, with its claims file moved to `data/claims/vichy france/`. Ships with a claim before 25 June 1940, or that joined the Free French, stay `FR` France. All renamed units were new on this branch, so no published id changed.

- Renamed, nationality old value `France`, new value `Vichy France`: `FR-AV-COMMANDANT-TESTE` to `VIC-AV-COMMANDANT-TESTE` (C22185, 5 July 1940); `FR-BB-BRETAGNE` to `VIC-BB-BRETAGNE` (C21950, 3 July); `FR-BB-PROVENCE` to `VIC-BB-PROVENCE` (C21952, 3 July); `FR-BC-DUNKERQUE` to `VIC-BC-DUNKERQUE` (C21951, 3 July; C21956, 6 July); `FR-BC-STRASBOURG` to `VIC-BC-STRASBOURG` (C21954, 3 July; C21955, 4 July); `FR-DD-MOGADOR` to `VIC-DD-MOGADOR` (C21953, 3 July); `FR-FORCE-X` to `VIC-FORCE-X` (C21957, 5 July; Godfroy's squadron was immobilized at Alexandria, and the notes do not show it going over to the British).
- Relations updated: `CR5336`, `CR5337`, `CR5339`-`CR5343` (subject old value the FR id, new value the VIC id; higher unit stays `FR-NAVY`). Loss `LC2672` (Bretagne): unit old value `FR-BB-BRETAGNE`, new value `VIC-BB-BRETAGNE`.
- Kept France: `FR-BB-LORRAINE` (C22184, 14 May 1940, before the armistice); `FR-NAVY` (C22186, 14 June 1940, before the armistice; it stays the parent of the Vichy ships in the relations); `FR-SS-NARVAL` (C21946, 26 June 1940: entered Malta to join de Gaulle, so Free French).
- Each changed unit, claim, relation and loss row carries a Review sentence with old value, new value and reason; the kept units and their claims carry a Review sentence saying why they stay France.
- Open: the Vichy allegiance row starts on 10 July 1940, so the nine Vichy claims dated 3-6 July 1940 have no side and the validator warns that their symbol shows identity Unknown. The published allegiance start was not changed.

## 30 December 2026 — Playfair vol. I naval and air claims, No. 237 (Rhodesian) Squadron to Southern Rhodesia (branch playfair-vol1-naval-air)

Scott, 30 Dec 2026, 4:58 PM ET: No. 237 (Rhodesian) Squadron gets its own Southern Rhodesia nationality code under rule 32.

- Vocabulary `data/nationalities.csv`: new nationality `SRH` Southern Rhodesia (folder `southern rhodesia`), following the pattern of `NRH`, `IND` and `SAF`. Old value none. New value this row.
- `data/nation_allegiance.csv`: new Allied row for `SRH`, 1939-09-03 to 1945-09-02, copied from the UK dates, citing R2371 and marked as not separately sourced, as for the other colonial nations. Old value none. New value this row.
- Unit id `UK-SQN-237` renamed `SRH-SQN-237`. Nationality old value `UK`, new value `Southern Rhodesia`. Claims file moved from `data/claims/uk/UK-SQN-237.csv` to `data/claims/southern rhodesia/SRH-SQN-237.csv`. The unit was new on this branch, so no published id changed.
- Rows touched: 1 unit row; 1 claim (`C22108`); 1 command relation (`CR5510`, subject old value `UK-SQN-237`, new value `SRH-SQN-237`). Each carries a Review sentence with the old value, the new value and the reason. The earlier unit note "Nationality UK: no Southern Rhodesia code exists; open for Scott." was removed because the point is now decided.
- No map-symbol rule was needed: the symbol checks passed without one.

## 30 December 2026 — Playfair vol. I naval and air claims, build refresh (branch playfair-vol1-naval-air)

`build/`, `data/references.csv`, `docs/coverage.md` and `docs/review/` regenerated once with `python3 scripts/review_sample.py`, `python3 scripts/build.py` and `python3 scripts/build_references.py` for the commits `14273792`, `bd9b5df8` and `b18b7ff1`. No data changed in this commit. `data/references.csv` R2371: old claim count 386, new value 704, reason: the 318 naval and air claims cite R2371. Nothing pushed.

## 30 December 2026 — Playfair vol. I naval and air claims, semantic test fixes (branch playfair-vol1-naval-air)

No data changed in this commit. Four semantic tests failed after the naval and air claims were added, each for a reason in the test itself or in a count the new claims change.

- `scripts/semantic_tests.py` scenarios 45-48: the batch filters `BATCH45`-`BATCH48` now require a 5-character claim id, the same check as scenarios 35-44 (standing rule 33). Old value: a plain string range, so the five-digit ids C21920-C22230 sorted inside those four-digit ranges and were counted as FMS batch rows. New value: only 5-character ids count. Reason: the Playfair naval and air claims C21913-C22230 are five-digit ids.
- `scripts/semantic_tests.py` scenario 316: old expected only the 1944 relations of UK-SQN-033, UK-SQN-080 and UK-SQN-274. New value: the same 1944 relations plus each squadron's earlier Playfair vol. I (R2371) relation assigned to UK-RAF-ME, closed on 1944-06-05 (inferred). Reason: those squadrons served in the Middle East in 1940-41 and that earlier service is now recorded. The 1944 relations are still checked exactly.
- `scripts/semantic_tests.py` scenario 341: `OP-FRONT-BALKANS` expected `claims_direct`. Old value: 493. New value: 520. Reason: the Playfair vol. I naval and air claims added 27 claims on that front.

## 30 December 2026 — Playfair vol. I (R2371) naval and air claims (branch playfair-vol1-naval-air)

Entered from the existing private notes of Playfair, *The Mediterranean and Middle East*, vol. I (R2371). No new source reading. Naval and air units are modelled as on the Greek abridged history branch: new naval and air units have scope `out_of_scope` (standing rule 22), `parent_unit_id` is blank, and the parent is a command relation.

**Counts.** 318 claims C21913-C22230. 205 new units. Reused units already in the data: UK-CL-AJAX, UK-CL-GLASGOW, UK-CA-HAWKINS, UK-CL-ORION, UK-BB-RAMILLIES, UK-BB-WARSPITE, UK-CL-DESPATCH, UK-CL-ARETHUSA, AUS-CL-HOBART, UK-SQN-033, UK-SQN-080, UK-SQN-223, UK-SQN-228, UK-SQN-274, UK-FAA-808, UK-FAA-819, UK-AIR-GRE. 51 new places PL7216-PL7266. 212 command relations CR5327-CR5538. 12 losses LC2671-LC2682. 4 strength rows STR0067-STR0070. 13 people PE0921-PE0933. 12 commander tenures UC1010-UC1021. 1 staff appointment SA0014 (Willis, chief of staff). No new conflict group. No events table rows.

**Annotations.**
- Dates given only as a month, "early", "mid" or a span are entered as a day inside that span and marked inferred in the claim note, with old value none, new value the entered date, and the reason.
- Sea positions and representative points are confidence 0.5 or 0.3, and the note says the point is inferred where the source gives no position.
- Fifteen relations on reused ships and squadrons that already have a later published relation are closed the day before that later relation. Old value: open. New value: the day before the later relation. Reason: an open 1940 relation would overlap the later one. The end is inferred and the evidence link states it.
- French ships of 1940 are nationality France. The Vichy code VIC has no unit yet. Open for Scott.
- No. 237 (Rhodesian) Squadron is nationality UK. No Southern Rhodesia code exists. Open for Scott.
- Gibraltar places use country GB, because GI is not in the country vocabulary.
- Richelieu at Dakar, Jean Bart at Casablanca, Furious at Takoradi, and the repair ship Resource were not entered: no suitable place, or no dated place. Their unused unit rows were removed.

**Tests.** `scripts/semantic_tests.py` scenario 248: old expected exactly the 15 Greek-history naval and air units marked `out_of_scope`. New value: every unit marked `out_of_scope` has domain naval or air, and those 15 units are still marked. Reason: the Playfair naval and air units are marked the same way.

**Not changed.** No published claim id, unit, date or valid_from was changed. The notes are not in the repo. build/ is refreshed in the next commit. Nothing pushed.

## 30 December 2026 — Greek abridged history (R2372) claims, build refresh (branch greek-abridged-claims)

`build/`, `data/references.csv`, `docs/coverage.md` and `docs/review/` regenerated once with `python3 scripts/review_sample.py`, `python3 scripts/build.py` and `python3 scripts/build_references.py` for the Greek abridged history commits from chunk 1 (`bd43f621`) through chunk 4 (`ee3b27ea`). No data row changed in this commit.

`scripts/semantic_tests.py` scenarios 43 and 44: the batch filters `BATCH43` and `BATCH44` now require a 5-character claim id, the same check as scenarios 38-41 (standing rule 33). Old value: a plain string range, so five-digit ids from C21640 and C21790 sorted inside those four-digit ranges. New value: `len(claim_id) == 5` and the same string range. Reason: the Greek abridged history claims use five-digit ids, and the text comparison counted them in the FMS batches. No expectation changed.

- `scripts/semantic_tests.py` scenario 341: `OP-FRONT-BALKANS` expected `claims_direct`. Old value: 15. New value: 493. Reason: the Greek abridged history (R2372) added 478 claims on that front, so the count is the 15 Playfair claims plus those 478. Extent quality stays `broad`, and participation rows stay present.

- `scripts/semantic_tests.py` scenario 248: old expected no unit with `scope` set, new value the 15 naval and air units of this source marked `out_of_scope`. Reason: standing rule 22.
- `scripts/semantic_tests.py` scenario 338: old expected no symbol warning, new value allows only a missing side on a claim dated before 1 September 1939. Reason: this source has Greek and Italian claims from 1 March 1939, and a new August 1939 allegiance row would change the Italian periods checked by scenario 337. Any other warning still fails.
- `data/sidc_function_map.csv`: `GA02` name pattern adds `Coastal Defence`, and `GI01` adds `Klissoura Team`. Old value: the previous patterns. New value: those patterns plus the new names. Reason: GRE-CD-HC and GRE-DET-KLISSOURA fell through to GZ99.

## 30 December 2026 — Greek abridged history (R2372) claims, chunk 4: Balkans date floor, held pre-war rows, eve-of-war dates, naval and air lines (branch greek-abridged-claims)

**Date floor.** The Balkans theater date floor in `schema/theaters.json` is 1939-03-01. Old value: 1940-10-28. New value: 1939-03-01. Reason: Scott, 30 Dec 2026: record claims regardless of date (rule 30); pre-war Greek and Italian dispositions. The earliest held pre-war row is 1 March 1939, before the Italian invasion of Albania on 7 April 1939, so the floor is earlier than 7 April 1939. The theater start date stays 1940-10-28. No check copies the floor separately; `scripts/theaters.py` reads `date_floor`.

**Held pre-war rows.** 71 held rows dated before 27 October 1940 were entered as C21821-C21891, renumbered from their unpublished chunk 1 ids. Each row records the old claim id, the new claim id and the reason. The 45 held rows dated 27 October 1940 were not entered again: they are the same unit and event as claims already in the data that had been moved to 28 October, and those claims were restored instead. Three units held with them were added: GRE-INF-BDE-07, GRE-INF-051-1 and GRE-INF-051-2. GRE-INF-013D and GRE-INF-BDE-16 were already present. Parent relations for these units are CR5312-CR5316, with new ids because the dropped chunk 1 relation ids were later reused. CR5315 and CR5316 start on 1940-09-01. Old value of the start: 1940-08-29. New value: 1940-09-01. Reason: `valid_from_basis` claim_date requires the date of the first linked claim. Confidence 0.4 on 24 held rows was changed to 0.3. Old value: 0.4. New value: 0.3. Reason: the confidence vocabulary allows only 0.1, 0.3, 0.5, 0.7 and 0.9. Parent ids on the held claim rows were cleared. Old value: the parent unit id. New value: blank. Reason: parents are recorded in the command relations. People PE0918-PE0920 and tenures UC1007-UC1009 were added for commanders named on four held rows, and UC0969 was linked to C21886.

**Eve-of-war dates.** 37 claims that had been moved from 27 October to 1940-10-28 because of the floor were restored to 1940-10-27: C21435-C21438, C21440-C21469, C21497, C21748 and C21749. Old value: 1940-10-28. New value: 1940-10-27. Reason: floor lowered. The same change was made on 30 commander tenures UC0950-UC0962 and UC0964-UC0981, and on 19 command relations CR5259, CR5261-CR5268 and CR5275-CR5284, whose starts had been moved with those claims.

**Naval and air.** 21 claims C21892-C21912 for naval and air lines previously marked out of scope, plus the coastal defence command, which is ground under rule 23. Units: GRE-NAVY, GRE-DD-HYDRA, GRE-DD-KING-GEORGIOS, GRE-DD-QUEEN-OLGA, GRE-CL-ELLI, GRE-CA-AVEROF, GRE-AUX-ORION, GRE-PG-A6, GRE-AIR, GRE-AIR-ARMY, GRE-AIR-NAV, IT-AIR, UK-AIR-GRE, GER-AIR-SQN-001, GER-AIR-SQN-001-3, GRE-CD-HC. Places PL7204-PL7215. Relations CR5317-CR5326. Losses LC2669-LC2670 for the Elli (8 killed, 26 wounded). Ships are echelon `naval_unit` with `ship_type` where a code exists. Sea positions are kind `sea_position`, confidence at most 0.5. Air units use the air ladder. Naval and air units are marked `scope` `out_of_scope`. No new ship class or aircraft type was added. Dates and places inferred where the source gives only a month or no position are annotated on the claim.

**Not changed.** build/ was not refreshed. Nothing was pushed. Drive was not touched. The zip was not rebuilt.

## 30 December 2026 — Greek abridged history (R2372) claims, chunk 3: completion pass, chapters 1-4 (branch greek-abridged-claims)

**Counts, chunk 3.** 213 claims citing R2372 (Greece 182, Italy 31), C21608-C21820; 30 units; 3 places PL7201-PL7203 (PL7200 was a duplicate of Arta and was not kept); 14 command relations CR5298-CR5311; 20 losses and captures LC2649-LC2668; 5 events EV0317-EV0321; 2 strength rows STR0065-STR0066; 2 people PE0916-PE0917; 4 tenures UC1003-UC1006.

**EFAS.** The A' Army Corps and the B' Army Corps are placed under the Epirus Field Army Section from 14 February 1941. CR5298 (A' Army Corps) is evidenced by the corps claim C21608. CR5299 (B' Army Corps) is evidenced by the corps claim C21609. Both evidence claims belong to the corps.

**Annotations.**
- Eve-of-war Italian dispositions whose text says 27 October 1940 are dated 1940-10-28, because the Balkans theater accepts no claim before that day. Old value of the date: 27 October 1940. New value: 1940-10-28. Reason: theater date floor.
- C21750, IT-DIV-019 on 28 October 1940, was dropped: old value a new row, new value none; reason: same unit, date and event type as C21444. Later claim ids were closed up, so the chunk 3 claims run C21608-C21820 with no gaps.
- Duplicate rows dropped earlier in this pass, before the ids were closed up: GRE-INF-005D 13 November 1940 (existing C21535), GRE-EVZ-039 29 October 1940 (existing C21480), GRE-DET-METSOVON 29 October 1940 (existing C21499), and GRE-INF-008D 30 November 1940 (existing C21645).
- End-of-December 1940 placements of the Acqui, Giulia and Bari Divisions opposite the B' Army Corps (C21784-C21786) are dated 1940-12-31. Old value: "end of December 1940". New value: 1940-12-31. Reason: the text gives no day.
- LC2668, Italian losses 9-26 March 1941: the source gives over 11,800 killed and wounded together. Entered under killed, count 11800, as a lower bound. Old value: none. New value: this row.
- CR5311, Combat Team of the A' Army Corps assigned to the A' Army Corps: valid_from set to 1940-12-08, the date of evidence claim C21814. The note says the team was at Kakavia from 5 December.

**Not changed.** The held pre-war rows stay outside the repo. The Balkans date floor is unchanged. No new conflict group.

## 30 December 2026 — Greek abridged history (R2372) claims, chunk 2: chapters 3-4, 14 November 1940 to 26 March 1941 (branch greek-abridged-claims)

**Renumbering.** Chunk 1 claim ids were unpublished. They were renumbered to run contiguously from C21435: old C21500-C21630 with gaps became C21435-C21545. Every reference to those ids in the data tables, the chunk 1 checklist and this changelog was updated. Command relations were renumbered to CR5259-CR5286 with no gaps. The mapping is kept outside the repo.

**Counts, chunk 2.** 62 claims citing R2372 (Greece 59, Italy 3), C21546-C21607; 8 units; 9 places PL7191-PL7199; 11 command relations CR5287-CR5297; 21 losses and captures LC2628-LC2648; 9 events EV0308-EV0316; 3 strength rows STR0062-STR0064; 6 people PE0910-PE0915; 12 tenures UC0991-UC1002.

**Conflicts with published Playfair claims.** Published ids, units and dates are unchanged.
- C21424 Pogradec: conflict group G590. New claims C21546 (30 November 1940, reconnaissance troops of the C' Army Corps) and C21547 (7 December 1940, XVII Division), both on GRE-ARMY, status alternate. C21424: conflict_group_id old value blank, new value G590; claim_status unchanged (preferred); reason recorded in its notes.
- C21425 Agii Saranda and Argyrokastro: conflict group G591. New claims C21548 (Agii Saranda, 6 December 1940) and C21549 (Argyrokastro, 8 December 1940), both on GRE-ARMY, status alternate. C21425: conflict_group_id old value blank, new value G591; claim_status unchanged (preferred); reason recorded in its notes.

**Changed relation.** CR5273 (XV Division assigned to the C' Army Corps from 4 November 1940): valid_to old value blank, new value 1940-12-11; valid_to_basis old value open_at_last_claim, new value inferred_from_next_claim; valid_to_earliest old value blank, new value 1940-11-04; reason: the XV Division left the Koritsa area on the night of 5/6 December 1940 and was at the disposal of the B' Army Corps by 8 December, arriving at Fraseri on 12 December (R2372, ch. 3, 3.10). The new relation CR5293 records the assignment to the B' Army Corps from 12 December 1940.

**Not changed.** The held pre-war rows stay outside the repo. Eve-of-war rows stay dated 1940-10-28, as annotated in chunk 1. The Balkans date floor is unchanged.

**Not entered.** Many dated placements in chapters 3-4, especially subordinate regiments and detachments, and several command changes, remain. They are listed in the private checklist. Relations placing the A' and B' Army Corps under the new Epirus Field Army Section were not kept, because the evidence claim belongs to the field army section rather than to the corps.

## 30 December 2026 — Greek abridged history (R2372) claims, chunk 1: chapters 1-2, to 13 November 1940 (branch greek-abridged-claims)

Source: Hellenic Army General Staff, Army History Directorate, *An Abridged History of the Greek-Italian and Greek-German War 1940-1941 (Land Operations)* (Athens, 1997), English edition, read from the typed chapter text on stratistoria.wordpress.com. New reference `R2372` (official_history, family greek_official_history). The source is an official but abridged history; confidence is 0.7 where the text states unit, date and place, 0.5 where one of them is inferred, and 0.3 where the place is only a representative point.

**Counts.** 111 claims (Greece 72, Italy 39), ids C21435-C21545, renumbered in chunk 2 to run contiguously with no gaps; 51 units; 64 places `PL7127`-`PL7190`; 28 command relations `CR5259`-`CR5286`, renumbered in chunk 2 to run contiguously with no gaps; 23 losses and captures `LC2605`-`LC2627`; 5 events `EV0303`-`EV0307`; 9 strength rows `STR0053`-`STR0061`; 40 people `PE0870`-`PE0909`; 42 tenures `UC0949`-`UC0990`; 1 claim key exception; reference `R2372`.

**Claim ids.** The first prepared ids, `C21435`-`C21499`, belonged to rows dated before 28 October 1940 that were held back (see below), Those held rows stay outside the repo. After the chunk 2 renumbering, the entered claims run contiguously from `C21435`.

**Held back: dates before 28 October 1940.** 71 prepared claims for 1939 and August-September 1940 (peace stations, Plan IB and Plan IBa dispositions, the Italian occupation of Albania, the August 1940 measures) were taken out because validation rejects Balkans claims dated before 1940-10-28 (the Balkans date floor). They are kept outside the repo in the working checklist. Five units whose only claims were those rows were also left out: `GRE-INF-013D`, `GRE-INF-BDE-07`, `GRE-INF-BDE-16`, `GRE-INF-051-1`, `GRE-INF-051-2`. Entering them needs a decision on the date floor.

**Eve of war.** Claims the source dates "eve of 28 October 1940" or 27 October 1940 are dated 1940-10-28. Each carries: date old value 1940-10-27, new value 1940-10-28, inferred; reason: the Balkans theater accepts no claim dated before 1940-10-28, and the disposition still held on the morning of the attack. Tenures that start on the eve are dated 1940-10-28 the same way.

**Inferred places.** Where the source gives no place, a representative point is used and annotated in the claim notes (old value none, new value the place, inferred, with the reason). Examples: Tirana for the Italian high command in Albania; Korytsa for XXVI Corps and the 9th Army; Premeti for XXV Corps and the 11th Army; Heraklion for the V Division in Crete.

**Text slips.** "the all Division" read as I Division (`C21451`); "the VI Division had allocated" read as VIII Division (`C21476`); "November 29" read as 29 October (`C21524`, `C21525`); "IV Infantry Division" read as IV Infantry Brigade (`C21532`). Each is marked inferred in the claim notes.

**Conflicts with published Playfair claims.** Published ids, units and dates are unchanged.
- `C21418` Centauro: conflict group `G587`. New claim `C21439`, status alternate, places Centauro at Tepeleni-Argyrocastro on the eve of the attack, against the inferred Tirana of `C21418`. `C21418`: conflict_group_id old value blank, new value `G587`; claim_status unchanged (preferred); reason recorded in its notes.
- `C21417` start of the Italian attack: new claim `C21475` gives 0530, half an hour before the 0600 deadline. A conflict group was tried (`G588`) and rejected by validation, because the two claims differ only in the time of day, not in date or place. `G588` was removed from both claims (conflict_group_id old value `G588`, new value blank), and the pair is listed in `data/claim_key_exceptions.csv`; both stay preferred.
- Tenure `UC0947` (Soddu from 10 November 1940): new alternate tenure `UC0949`, Soddu from 8 November 1940, conflict group `G589`, status alternate. `UC0947` is unchanged. `UC0946` (Prasca) is unchanged; its published end of 10 November is not altered.
- `C21424` (Pogradec) and `C21425` (Agii Saranda and Argyrokastro) belong to chapter 3 and are left for the next chunk. `C21430` (20th Division): chapters 1-4 do not place it, so no claim was added.

**Other notes.** `parent_unit_id` on the new claims is blank, as in the Playfair entries; parents are in the command relations. The Italian Cavalry Division in Albania is entered as `IT-CAV-DIV`, named as the source prints it. The 2nd Alpine Division is entered as Tridentina, inferred: the blog text does not print the name.

## 30 December 2026 — Playfair, *The Mediterranean and Middle East*, vol. I (R2371) claims, documentation (branch playfair-vol1-claims)

Docs only; no data row changed.

- `schema/README.md`: new section "Nationality of Commonwealth and colonial units (Scott, 30 Dec 2026)": Commonwealth and colonial units take the nationality of the country or colony they were raised in, under wartime polity names; mixed formations, British headquarters and units of unstated origin stay UK; new nations get a three-letter code that starts the unit id; codes added on this branch `NGA`, `GCO`, `NYA`, `KEN`, `SDN`, `BSO`, `NRH`; the Allied side rows of the colonial nations copy the UK dates, are not separately sourced, and are open for sourcing later.
- `docs/HANDOFF.md` (private, not committed): standing rules 30-34 appended after rule 29: theater and time (claims for every unit found, regardless of theater, date or location; cites Scott, 15 December 2026); people, commanders and staff (summary of the 28 December 2026 people schema); nationality of Commonwealth and colonial units; semantic test batch filters compare claim ids numerically or by length; Drive sync after renames or moves. A current-state row for this branch was added, and the Drive sync section notes rule 34.

## 30 December 2026 — Playfair, *The Mediterranean and Middle East*, vol. I (R2371) claims, nationality fix for the 1st Northern Rhodesia Regiment (branch playfair-vol1-claims)

- `UK-INF-NRR-1` to `NRH-INF-NRR-1`, 1st Battalion, Northern Rhodesia Regiment; nationality old value `UK`, new value `Northern Rhodesia`; claims moved from `data/claims/uk` to `data/claims/northern rhodesia`. Reason: Scott, 30 Dec 2026: colonial units get their own nationality where clear; mixed formations stay UK; wartime polity names. The approved list was only examples, and the rule covers this unit because its origin is clear.
- Vocabulary: new nationality `NRH` Northern Rhodesia (folder `northern rhodesia`), old value none. `data/nation_allegiance.csv`: new Allied row for `NRH`, 1939-09-03 to 1945-09-02, as for the UK; side taken from the UK row, no separate declaration source read. Old value none. Reason: Scott, 30 Dec 2026: colonial units get their own nationality where clear; mixed formations stay UK; wartime polity names.
- Rows touched: 1 unit row; 4 claims; 1 command relation (`CR5170`); 1 relation evidence link. Each carries the note "Review: nationality change; unit id old value `UK-INF-NRR-1`, new value `NRH-INF-NRR-1`; reason: ...".

## 30 December 2026 — Playfair, *The Mediterranean and Middle East*, vol. I (R2371) claims, colonial nationality fix: side of the 2nd Ethiopian Battalion (branch playfair-vol1-claims)

- `data/unit_allegiance_overrides.csv`: new row `ETH-INF-ETH-2`, Allied, 1940-11-30 to 1941-02-03. Old value none. Reason: Scott, 30 Dec 2026: colonial units get their own nationality where clear; mixed formations stay UK; wartime polity names. The Ethiopia allegiance row starts on 1941-02-04, so claim `C21382` of 1940-11-30 had no side and the symbol check failed. The battalion was raised and led by the British and fought with Gideon Force on the Allied side (p. 404).

## 30 December 2026 — Playfair, *The Mediterranean and Middle East*, vol. I (R2371) claims, nationality fix for colonial units (branch playfair-vol1-claims)

**Decision.** Scott, 30 Dec 2026: colonial units get their own nationality where clear; mixed formations stay UK; wartime polity names. Approved by Scott on PR #221.

**Convention.** As for India and South Africa: the nationality value is the name in `data/nationalities.csv`, the claims folder is that name in lower case, and the unit-id prefix is the nationality code.

**Vocabulary.** New nationalities, old value none: `NGA` Nigeria (folder `nigeria`), `GCO` Gold Coast (folder `gold coast`), `NYA` Nyasaland (folder `nyasaland`), `KEN` Kenya (folder `kenya`), `SDN` Sudan (folder `sudan`), `BSO` British Somaliland (folder `british somaliland`). Each needs a side, so `data/nation_allegiance.csv` gets one Allied row per new nationality, 1939-09-03 to 1945-09-02, as for the UK; side taken from the UK row, no separate declaration source read. `ETH` Ethiopia already existed, with its allegiance row. Reason: Scott, 30 Dec 2026: colonial units get their own nationality where clear; mixed formations stay UK; wartime polity names.

**Units changed (15).** Each unit row, its claims, and the relations, evidence links, losses and tenures that name it carry the note "Review: nationality change; unit id old value ..., new value ...; reason: ...". `STR0041` (Sudan Defence Force strength) has no note column, so its change is recorded here: unit id old value `UK-SDF`, new value `SDN-SDF`.

- `UK-BDE-023NIG` to `NGA-BDE-023NIG`, 23rd Nigerian Infantry Brigade; nationality old value `UK`, new value `Nigeria`.
- `UK-BDE-NIG` to `NGA-BDE-NIG`, Nigerian Brigade Group (West African contingent, Kenya); nationality old value `UK`, new value `Nigeria`.
- `UK-BDE-024GC` to `GCO-BDE-024GC`, 24th Gold Coast Infantry Brigade; nationality old value `UK`, new value `Gold Coast`.
- `UK-BDE-GC` to `GCO-BDE-GC`, Gold Coast Brigade Group (West African contingent, Kenya); nationality old value `UK`, new value `Gold Coast`.
- `UK-INF-KAR-1` to `NYA-INF-KAR-1`, 1st Battalion, King's African Rifles; nationality old value `UK`, new value `Nyasaland`.
- `UK-INF-KAR-2` to `NYA-INF-KAR-2`, 2nd Battalion, King's African Rifles; nationality old value `UK`, new value `Nyasaland`.
- `UK-INF-KAR-5` to `KEN-INF-KAR-5`, 5th King's African Rifles; nationality old value `UK`, new value `Kenya`.
- `UK-SDF` to `SDN-SDF`, Sudan Defence Force; nationality old value `UK`, new value `Sudan`.
- `UK-SDF-EAC-3` to `SDN-SDF-EAC-3`, No. 3 Company, Eastern Arab Corps, Sudan Defence Force; nationality old value `UK`, new value `Sudan`.
- `UK-SDF-FB` to `SDN-SDF-FB`, Frontier Battalion, Sudan Defence Force; nationality old value `UK`, new value `Sudan`.
- `UK-SDF-MI-6` to `SDN-SDF-MI-6`, No. 6 Mounted Infantry Company, Sudan Defence Force; nationality old value `UK`, new value `Sudan`.
- `UK-SDF-MMG-3` to `SDN-SDF-MMG-3`, No. 3 Motor Machine-Gun Company, Sudan Defence Force; nationality old value `UK`, new value `Sudan`.
- `UK-SDF-MMG-5` to `SDN-SDF-MMG-5`, No. 5 Motor Machine-Gun Company, Sudan Defence Force; nationality old value `UK`, new value `Sudan`.
- `UK-SCC` to `BSO-SCC`, Somaliland Camel Corps; nationality old value `UK`, new value `British Somaliland`.
- `UK-INF-ETH-2` to `ETH-INF-ETH-2`, 2nd Ethiopian Battalion; nationality old value `UK`, new value `Ethiopia`.

King's African Rifles: Playfair does not name the home colony of the battalions. The 1st and 2nd Battalions were Nyasaland battalions and the 5th a Kenya battalion, by the standard battalion numbering (1st and 2nd Nyasaland, 3rd and 5th Kenya, 4th Uganda, 6th Tanganyika).

**Rows touched.** 15 unit rows; 30 claims; 14 command relations; 14 relation evidence links; 3 loss rows; 3 tenures; 1 strength row.

**Left UK.** `UK-INF-001AD` 1st African Division (later 11th) and `UK-INF-002AD` 2nd African Division (later 12th): mixed Nigerian or Gold Coast and East African brigades. `UK-BDE-EA-1`, `UK-BDE-EA-2`, `UK-BDE-021EA`, `UK-BDE-022EA`, `UK-BDE-025EA` East African brigades: King's African Rifles brigades whose battalions are not all shown to share one colony (Playfair p. 179: the KAR brigades drew battalions from Kenya and Uganda, and from Tanganyika and Nyasaland). `UK-GAZELLE` Gazelle Force and `UK-GIDEON` Gideon Force: mixed forces. `UK-CMD-EAF` East Africa Force, `UK-CMD-SUDAN` Troops in the Sudan and `UK-CMD-BSL` British Somaliland force: British headquarters groups. `UK-INF-NRR-1` 1st Battalion, Northern Rhodesia Regiment: Northern Rhodesian, but not in the approved list; left for Scott. `UK-RA-EALB-1` 1st East African Light Battery and `UK-REC-EA` East African Reconnaissance Regiment: colony not stated.

Earlier changelog entries on this branch still use the old ids.

