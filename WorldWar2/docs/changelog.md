## 30 December 2026 — Playfair, *The Mediterranean and Middle East*, vol. I (R2371) claims, nationality fix for Indian and South African units (branch playfair-vol1-claims)

**Decision.** Scott, 30 Dec 2026: Indian and South African units get their own nationality; colonial African units stay UK. Approved by Scott on PR #221.

**Convention.** Follows the other dominions: the nationality value is the name in `data/nationalities.csv` (`India`, `South Africa`), the claims folder is that name in lower case (`data/claims/india`, `data/claims/south africa`), and the unit-id prefix is the nationality code (`IND`, `SAF`), as `AUS-` ids sit in `australia`. Both nationalities and their allegiance rows already existed, so no vocabulary was added.

**Units changed (33).** Each unit row, its claims, and the relations, evidence links, losses and tenures that name it carry the note "Review: nationality change; unit id old value ..., new value ...; reason: ...".

*India:*

- `UK-BRIGGS` to `IND-BRIGGS`, Briggs's force (7th Indian Infantry Brigade Group, northern Eritrea); nationality old value `UK`, new value `India`.
- `UK-CAV-SKINNER` to `IND-CAV-SKINNER`, Skinner's Horse; nationality old value `UK`, new value `India`.
- `UK-INF-004ID` to `IND-INF-004ID`, 4th Indian Division; nationality old value `UK`, new value `India`.
- `UK-INF-005IB` to `IND-INF-005IB`, 5th Indian Infantry Brigade; nationality old value `UK`, new value `India`.
- `UK-INF-005ID` to `IND-INF-005ID`, 5th Indian Division; nationality old value `UK`, new value `India`.
- `UK-INF-007IB` to `IND-INF-007IB`, 7th Indian Infantry Brigade; nationality old value `UK`, new value `India`.
- `UK-INF-009IB` to `IND-INF-009IB`, 9th Indian Infantry Brigade; nationality old value `UK`, new value `India`.
- `UK-INF-010IB` to `IND-INF-010IB`, 10th Indian Infantry Brigade; nationality old value `UK`, new value `India`.
- `UK-INF-011IB` to `IND-INF-011IB`, 11th Indian Infantry Brigade; nationality old value `UK`, new value `India`.
- `UK-INF-029IB` to `IND-INF-029IB`, 29th Indian Infantry Brigade; nationality old value `UK`, new value `India`.
- `UK-INF-BAL-4-10` to `IND-INF-BAL-4-10`, 4/10th Baluch Regiment; nationality old value `UK`, new value `India`.
- `UK-INF-FFR-3-12` to `IND-INF-FFR-3-12`, 3/12th Frontier Force Regiment; nationality old value `UK`, new value `India`.
- `UK-INF-FFRIF-6-13` to `IND-INF-FFRIF-6-13`, 6/13th Frontier Force Rifles; nationality old value `UK`, new value `India`.
- `UK-INF-GAR-3-18` to `IND-INF-GAR-3-18`, 3/18th Royal Garhwal Rifles; nationality old value `UK`, new value `India`.
- `UK-INF-MAH-2-5` to `IND-INF-MAH-2-5`, 2/5th Mahratta Light Infantry; nationality old value `UK`, new value `India`.
- `UK-INF-MAH-3-5` to `IND-INF-MAH-3-5`, 3/5th Mahratta Light Infantry; nationality old value `UK`, new value `India`.
- `UK-INF-PUN-1-2` to `IND-INF-PUN-1-2`, 1/2nd Punjab Regiment; nationality old value `UK`, new value `India`.
- `UK-INF-PUN-3-1` to `IND-INF-PUN-3-1`, 3/1st Punjab Regiment; nationality old value `UK`, new value `India`.
- `UK-INF-PUN-3-14` to `IND-INF-PUN-3-14`, 3/14th Punjab Regiment; nationality old value `UK`, new value `India`.
- `UK-INF-PUN-3-15` to `IND-INF-PUN-3-15`, 3/15th Punjab Regiment; nationality old value `UK`, new value `India`.
- `UK-INF-PUN-3-2` to `IND-INF-PUN-3-2`, 3/2nd Punjab Regiment; nationality old value `UK`, new value `India`.
- `UK-INF-RR-1-6` to `IND-INF-RR-1-6`, 1/6th Rajputana Rifles; nationality old value `UK`, new value `India`.
- `UK-INF-RR-4-6` to `IND-INF-RR-4-6`, 4/6th Rajputana Rifles; nationality old value `UK`, new value `India`.
- `UK-INF-SIKH-4-11` to `IND-INF-SIKH-4-11`, 4/11th Sikhs; nationality old value `UK`, new value `India`.

*South Africa:*

- `UK-AA-001SA` to `SAF-AA-001SA`, 1st South African Anti-Aircraft Brigade; nationality old value `UK`, new value `South Africa`.
- `UK-BDE-001SA` to `SAF-BDE-001SA`, 1st South African Infantry Brigade Group; nationality old value `UK`, new value `South Africa`.
- `UK-BDE-002SA` to `SAF-BDE-002SA`, 2nd South African Infantry Brigade; nationality old value `UK`, new value `South Africa`.
- `UK-BDE-005SA` to `SAF-BDE-005SA`, 5th South African Infantry Brigade; nationality old value `UK`, new value `South Africa`.
- `UK-DIV-001SA` to `SAF-DIV-001SA`, 1st South African Division; nationality old value `UK`, new value `South Africa`.
- `UK-INF-DEOR-1` to `SAF-INF-DEOR-1`, 1st Duke of Edinburgh's Own Rifles; nationality old value `UK`, new value `South Africa`.
- `UK-INF-NMR-1` to `SAF-INF-NMR-1`, 1st Natal Mounted Rifles; nationality old value `UK`, new value `South Africa`.
- `UK-INF-RNC-1` to `SAF-INF-RNC-1`, 1st Royal Natal Carbineers; nationality old value `UK`, new value `South Africa`.
- `UK-INF-TS-1` to `SAF-INF-TS-1`, 1st Transvaal Scottish; nationality old value `UK`, new value `South Africa`.

**Rows touched.** 33 unit rows; 92 claims; 52 command relations; 38 relation evidence links; 16 loss rows; 16 tenures. No strength, event, staff appointment or activity row names these units. No sidc rule or semantic test names these unit ids, and the symbol rules still match by name.

**Not changed.** No unit that existed before this branch is Indian or South African. Left as UK, as decided: the King's African Rifles battalions, the 1st and 2nd African Divisions (later 11th and 12th), the East African brigades, the West African brigades (23rd Nigerian, 24th Gold Coast, Nigerian and Gold Coast brigade groups), the Sudan Defence Force and its companies, the Somaliland Camel Corps, the Northern Rhodesia Regiment, the 1st East African Light Battery and the East African Reconnaissance Regiment. Also left as UK: `UK-GAZELLE` Gazelle Force (Skinner's Horse with a Sudan Defence Force machine-gun group) and `UK-GIDEON` Gideon Force (Sudan Defence Force Frontier Battalion, 2nd Ethiopian Battalion and Operational Centres), mixed forces, and `UK-INF-ETH-2` 2nd Ethiopian Battalion.

Earlier changelog entries on this branch still use the old ids.

