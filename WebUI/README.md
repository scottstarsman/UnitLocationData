# WWII Unit Locations

A local React / TypeScript / MapLibre web app for exploring sourced WWII unit locations. The current build contains 14,877 claims for 3,199 observed units out of 3,325 catalogued units. Recorded claim dates span August 1, 1939 through May 31, 1945. Western Europe accounts for most observations. The build also covers the Eastern Front, Pacific, home Germany, Mediterranean and Scandinavia. See [Data notes](DATA_NOTES.md) for counts and input files.

The default date is June 23, 1944, within the loaded date range. The initial map frames Western Europe when its data is available, with “All theaters” still selected. Scott's June 23, 1944 situation map inspired the palette and compact symbols.

## Run

Use Node.js 22.12 or newer and npm.

```powershell
cd WebUI
npm ci
npm run dev
```

Open the local URL printed by Vite, normally `http://127.0.0.1:5173/`. Keep that terminal running while using the app; press Ctrl+C to stop it.

```powershell
npm run build       # prepare the data, type-check, and build dist/
npm test            # map-bound and initial-theater tests
npm run preview     # serve the built application locally
```

`npm run dev` and `npm run build` regenerate the app's data package. `npm run data:prepare` regenerates it on its own. The current tests use fixtures and can run after `npm ci` without a prepared data package. Dependencies are pinned in `package.json` and `package-lock.json`.

## Using the atlas

- **Situation:** scrub the daily slider, type/pick a date, step one day, jump to the next/previous observation date, or play at 1–10 days per second. Playback stops at the end. Next/previous observation dates respect active filters and, in history mode, the selected formations/range.
- **Theater view:** selecting a theater moves the map to the extent of its recorded observations, even if the selected date or other filters leave it with no visible markers. Selecting “All theaters” returns to the opening view, which frames Western Europe when available and otherwise frames the theater with the most observations. Use “Fit visible observations” to zoom to the points currently shown.
- **Campaign / operation view:** selecting an operation fits all recorded locations for it and its descendants. A theater filter clears if the operation has no observations in that theater. If the selected date is outside the range of matching observations or shows no matching markers, the timeline jumps to the first matching observation. Other filters stay active. In Movement history, the range expands when needed to include the jump. If there are no matching observations, the date stays in place. Selecting “All operations” returns to the selected theater's view, or the opening view if all theaters are selected, and keeps the date.
- **Formation list:** search by name, ID or nationality. Filter by nation, echelon, theater and operation. Operation filters include descendants. The list is a catalogue, so it can include units without a visible observation on the selected date. Enable the catalogue's placeholder checkbox to include units with no claims.
- **Observation age:** the default map includes the latest observations within 30 days. Choose same-day-only, 7 days, 14 days, 30 days, or any earlier observation. Older ground markers use dashed outlines. Older naval and aviation symbols use lighter fills. The `−Nd` label gives the observation's age in days. These are last recorded positions.
- **History:** check formations in the list or add them from their detail panel. Switch to Movement history, choose the date range, and optionally fit the map. By default, points are revealed only up to the slider date. “Show entire range” also displays later points in the chosen range. Each selected unit has a color; points are inspectable and labels show dates where space permits. The observation-age limit applies to current symbols, not the past points in a selected history range.
- **Details:** select a unit symbol, formation name, history point/date label, or chronology record. Inspect point meaning, precision, location provenance, confidence, command entries, strength where recorded, source links and locators, and original caveats. The chronology includes all that unit's claims, including alternatives and later records. Inspecting a record does not change the slider date; “Go to date” does.
- **Interpretation:** the guide explains point meanings, competing claims and attribution. Keyboard users can tab through controls; `/` focuses formation search and Escape closes the guide/formation drawer.

Multiple observations on a unit's latest day are retained rather than reduced to an arbitrary single position. Preferred and disputed claims are enabled by default; alternate claims are optional. History connectors are straight dashed links between successive unambiguous preferred observations, with direction arrows. Conflicts, ambiguous same-day records, and filtered-out intervening observations break connectors. These lines are not sourced routes, speed measurements or continuous locations. No interpolation or front lines are invented.

Ground markers use compact infantry, armor and headquarters symbols inspired by the reference. Naval and aviation markers use the claim's military symbol code (SIDC), rendered by [milsymbol](https://github.com/spatialillusions/milsymbol). Air formations use aviation unit symbols. Missing or unsupported codes use a generic symbol for that domain.

## Data flow

`scripts/prepare-data.mjs` reads:

- `../WorldWar2/build/all_claims.csv`
- `../WorldWar2/build/coverage.csv`
- `../WorldWar2/build/operations.csv`
- `../WorldWar2/build/claim_references.csv`
- `../WorldWar2/data/units.csv`
- `../WorldWar2/data/references.csv`
- `../WorldWar2/data/nationalities.csv`

The script writes deterministic `public/data/atlas.json` and `public/data/manifest.json`. Vite copies them into the production build. The package includes typed booleans and numbers, ID arrays, parsed relationship and strength JSON, reference metadata and input hashes. Its manifest derives date bounds from the claim rows and uses a hash of the inputs as the web package version. Use the WWII Python validators and build freshness check for upstream verification.

Neither app generation nor the UI edits anything in WorldWar2. Regenerate the dataset upstream using its documented workflow before rebuilding the app when source data changes.

`src/engine.ts` contains pure calendar-date, observation selection, filter and history rules. `src/MapView.tsx` owns the map, overlays and symbol layout. `src/App.tsx` owns controls, selection and evidence panels. Calendar calculations use UTC day numbers to avoid local timezone shifts. Activity annotations and command entries are displayed as recorded by the selected claim; this version does not reconstruct an activity state or command tree for arbitrary dates.

The URL retains selected date, mode and history unit IDs. Filters, history bounds, playback and viewport are session-only in this version.

## Geography, network and attribution

The app requests a detailed vector style/tiles from **OpenFreeMap**, with OpenMapTiles / OpenStreetMap attribution. It restyles that geography with the reference-inspired palette. This basemap is modern: roads, settlement extents and borders are not asserted to be historical. There is no API key or backend. CSS requests Barlow Condensed and DM Sans through Google Fonts, with local system fallbacks.

The bundled `public/geography/europe.geojson` provides an offline outline fallback. It contains 28 country features selected from Natural Earth's public-domain 1:50m country polygons; see its adjacent source note. No historical boundaries or detailed offline road network are included. If only some online tiles fail after the style loads, the app flags that condition; the detail layers may be incomplete.

The web viewer, like the rest of the repository, is licensed under **CC BY-SA 4.0** (root `LICENSE`). Dataset credit and source evidence must be retained. Coordinate attribution includes OpenStreetMap contributors and the recorded Wikipedia/Wikidata sources. See `CITATION.cff` and `WorldWar2/docs/reuse_and_attribution.md` for attribution instructions. Source-specific licensing is available in `data/references.csv` and in the generated package.

## Verification

The automated suite covers map bounds, opening theater selection and naval/aviation symbol rendering and fallbacks. See [Development notes](DEVELOPMENT_NOTES.md) for the original implementation's build and browser checks.

This is a local viewer; there is no hosted deployment in this release.
