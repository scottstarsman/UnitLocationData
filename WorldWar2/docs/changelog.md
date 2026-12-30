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

