# Sedona + Overture learning lab

An air-gap-friendly, VS Code notebook curriculum for learning how to inspect,
query, transform, analyse, and visualise a complete Overture Maps release with
Apache Sedona. The same twenty-one lessons support a read-only filesystem release
or an S3A-only release served to Docker Desktop on a Windows host.

The checked local reference release is `2026-07-22.0` (569 GiB). The notebooks
do not assume that all of it fits in memory: they read one Hive-partitioned
theme/type at a time, use Parquet-friendly bounding-box predicates first, and
only collect explicitly bounded results for tables or maps.

## Curriculum

| Notebook | What it teaches |
|---|---|
| `00_environment_and_release` | Runtime, release inventory, file and row scale |
| `01_shared_data_model` | IDs, geometry, bbox, names, sources, versions |
| `02_addresses` | Address fields, completeness, provenance, point maps |
| `03_base` | Bathymetry, infrastructure, land, cover, use, and water |
| `04_buildings` | Buildings, parts, physical attributes, parent relationships |
| `05_divisions` | Division points, areas, boundaries, hierarchy, perspectives |
| `06_places` | Categories, confidence, contact arrays, brands and addresses |
| `07_transportation` | Segments, connectors, linear referencing and topology |
| `08_cross_theme_etl` | Reusable spatial ETL and cross-theme derivation |
| `09_heavy_visualization` | Safe collection, aggregation, simplification and maps |
| `10_standalone_sedonaspark_clipped_roads` | Regional whole-road selection, named S3 exports, large maps |
| `11_world_airports_and_medium_runways` | Worldwide canonical airport infrastructure, regional runways, named GeoParquet exports and maps |
| `12_road_6_transportation_model` | Deep Road 6 route identity, directional segment graph, linear references, statistics and offline maps |
| `13_region_overview` | All named region presets and city boundaries together, layer controls, city navigation, public or internal WMS |
| `14_landmass_and_oceans` | Physical coastline surfaces, land/water masks including inland water, exact GeoParquet, indexed GeoPackages, GeoServer styles and offline previews |
| `15_world_countries` | Worldwide land-country polygons, offline interactive map, one full-resolution local or S3 GeoParquet file |
| `16_region_ports` | Regional port sites/candidates and maritime components, interactive map, one local GeoParquet file |
| `17_reconstructing_major_roads` | Complete regional motorway/trunk/primary carriageways, Road 6 before/after, source membership, diagnostics, optional GeoParquet |
| `18_city_roads` | City boundary plus metric buffer, complete road-class selection, counts and offline interactive map; Ofakim example |
| `19_world_water_transportation` | All worldwide water transportation segments, one complete GeoParquet export, and an offline interactive world map |
| `20_world_flight_routes` | PlaneQuery 2026 Q3 inferred connections, complete geodesic GeoParquet, and an offline map of recurring pairs |

Notebook 20 uses **PlaneQuery / ADSB.lol observations for July–September 2026**.
On a connected preparation machine, run:

```bash
python3 scripts/download-planequery.py --output /staging/planequery/2026-Q3
```

The helper downloads all 92 daily partitions (935 MB), pinned daily provenance,
and a pinned OurAirports reference, checks upstream digests, and writes a complete
manifest and SHA-256 inventory. `--resume` verifies and continues an interrupted
`.partial` folder. Transfer the whole finished bundle to
`<OVERTURE_RELEASE_URI>/external_sources/planequery/2026-Q3`, or set
`FLIGHT_ROUTES_URI` to another local folder or internal `s3a://bucket/prefix`.
The notebook verifies every input hash and never downloads missing data. Its
remarks document immutable source URLs, licenses, download/transfer commands,
and the choice of a single October 6 airport reference for quarterly geometry.

These are **inferred observed airport connections**, including general aviation,
with uneven ADS-B coverage and endpoint inference errors. They are not a complete
scheduled airline network. WGS84 shortest geodesics model connections rather than
actual aircraft tracks, and are split at the antimeridian in the stored geometry.
Every valid directed airport pair is exported to `world_flight_routes.geoparquet`,
with observation counts, active days, monthly counts, endpoint data and provenance.
The map shows all pairs observed on at least 14 distinct days by default
(`MAP_MIN_ACTIVE_DAYS`), independently of the complete export. Quality totals,
the source manifest, and every excluded observation are saved beside the layer.
Country context is optional and the default map makes no external requests.

Validate after staging the bundle:
`python3 scripts/validate-notebooks.py --notebooks 20 --run-dir .artifacts/planequery/validation`.
For a separately staged source directory, add `--flight-data-dir /path/to/planequery/2026-Q3`.
Run `bash scripts/test-flights-s3.sh` for PlaneQuery fixture S3 input/output/audit
checks on an isolated internal container network. The shared browser checker
exercises notebook 20's hover, pan/zoom, toggles, and world reset. Older OpenFlights
preparation/helper code remains available for reproducing historical experiments;
notebook 20 now uses PlaneQuery exclusively.

Notebook 19 selects every `transportation/segment` with `subtype='water'`,
independently of region and sample settings. It exports one full-resolution
`world_water_transportation.geoparquet` by default, preserving original source
fields, connector references, and geometry. Output uses the local derived
directory when no S3 destination is configured; choose `OUTPUT_MODE="s3"` and
`S3_OUTPUT_URI` for S3. Each run uses a unique directory and verifies the file.
The map includes all water segments, hover names/IDs, layer toggles, antimeridian
wrapping, and optional generalized country context. Display-only simplification
reduces browser work; set `MAP_SIMPLIFY_TOLERANCE=0` for every source vertex.
The GeoParquet always retains full detail. The map works offline by default.
Its separate feature/coordinate guards stop oversized previews without affecting
the complete export. These are Overture's mapped water routes, not a complete
inventory of commercial shipping services or observed vessel tracks.

Validate the world-water lesson with
`python3 scripts/validate-notebooks.py --notebooks 19 --run-dir .artifacts/world-water/validation`.
Run `tests/check_water_transportation_spark.py --output /results` in the pinned
Sedona image for selection, invalid geometry, display-budget, and exact export
fixtures. The existing `scripts/check-notebook-maps.cjs` checks the captured map's
offline rendering, hover, pan/zoom, and layer toggles.

Notebook 18 defaults to **Ofakim (אופקים), IL, with a 2 km boundary buffer**.
Edit `CITY_NAME`, `COUNTRY_CODE`, optional `CITY_DIVISION_ID`, `BUFFER_METERS`,
and `ROAD_CLASSES` in its configuration cell. The default car-road classes
include residential, service and living streets as well as major roads; use
`None` for all road classes or a custom tuple. This is a class-based inventory,
not vehicle-access verification. All matching whole segments stay in the
`roads` Spark DataFrame. The offline map shows the city, buffer and roads by
class with name/ID tooltips, and refuses to silently truncate above its editable
50,000-segment display limit. No export or online geocoder is required.

Validate the city lesson against the configured local release with
`python3 scripts/validate-notebooks.py --notebooks 18 --run-dir .artifacts/city-roads/validation`.
Run `tests/check_city_roads_spark.py` in the pinned Sedona image for city lookup,
metric buffer, exact road selection, and map-limit fixtures. Run the existing
`scripts/check-notebook-maps.cjs` on the validation attempt directory to verify
offline rendering, hover, pan/zoom, and layer toggles.

Notebook 17 reconstructs connected main carriageways without sampling the
analytical input. It excludes links, preserves source shape vertices, evaluates
heading rules, and joins only mutually unique compatible connector continuations.
Wikidata and network/ref identities take precedence over names; unnamed roads
use conservative same-class topology. Shared route memberships do not duplicate
geometry. Ambiguous branches, identity changes and unresolved direction remain
separate. The result is for analysis/cartography, not routing or access decisions.

The medium-region investigation on release `2026-07-22.0` found 78,251 main-road
segments. Only 3,832 contain route metadata, so inferred chains are labelled
separately. Road 6 must become two lines: 63 source segments northbound
(193.255 km) and 60 southbound (194.204 km), excluding its interchange link.
The validated reconstruction yields 14,485 features (352 motorway, 4,721 trunk,
9,412 primary), an 81.49% reduction while preserving all 494,889 main-road source
vertices. The Road 6 maps share a carriageway-detail view; the reconstructed
map has separate direction toggles.
Undivided roads remain one bidirectional feature; absence of a heading restriction
is explicitly treated as a bidirectional assumption. Whole intersecting segments
are retained, with region-limited continuity reported in diagnostics.

`reconstruct_major_roads` returns roads, membership, diagnostics, and summary
counts. Caps of 200,000 segments, 1,000,000 connector references, 2,000,000 vertices,
and 400,000 atomic pieces fail rather than truncate. Map limits affect only
display. `WRITE_ROADS=False` by default; enable it alongside `WRITE_DERIVED=true`
to use the existing local/S3 export settings. The output is one verified
`reconstructed_major_roads.geoparquet`, with fresh covering metadata and basic
road fields. Detailed source intervals and reconstruction diagnostics remain
separate tables.

For `sg-id-my` on release `2026-07-22.0`, set the following in notebook 17’s
configuration cell. The full territorial selection has 470,814 source segments,
1,142,833 connector references, and 3,876,549 vertices. Reconstruction runs
in the Python driver process alongside the Spark JVM. The verified run used
a 34 GiB container with a 9 GiB Spark driver heap.

```python
REGION_PRESET = "sg-id-my"
GRAPH_LIMITS = ReconstructionLimits(
    segments=500_000, connector_references=1_250_000,
    vertices=4_000_000, pieces=1_500_000,
)
```

Three segments in this release have distinct connector IDs at the same reported
linear position. When a connector matches a unique source vertex exactly,
reconstruction uses its WGS84 distance along the original line. The
`corrected_connector_reference` diagnostic records the segment, connector,
reported position, and recovered position.

Validate the new lesson alone with local output and retained evidence:

```bash
python3 scripts/validate-notebooks.py --notebooks 17 \
  --run-dir .artifacts/road-reconstruction/validation
```

This uses notebook 17’s selected preset, verifies deterministic results,
retains membership and diagnostics as Parquet, checks Road 6, and verifies exact
export read-back. Run `scripts/check-notebook-maps.cjs` against its attempt folder
for offline browser checks. Geometry fixtures run in the pinned Sedona image:
`python3 -m unittest discover -s tests -p test_road_reconstruction.py -v`.
`tests/check_road_reconstruction_spark.py <evidence-directory>` tests generated
regional selection and graph caps. After a complete notebook validation,
`tests/check_road_reconstruction_exports.py <attempt-directory> <release-directory>`
independently audits interval coverage, connector joins, source vertices, lengths,
and covering-box values using Arrow/Shapely; it does not call the reconstruction
implementation.

Notebook 16 uses the selected region preset,
including territorial waters by default. It scans Base land use, infrastructure,
water, and Places without an analytical sample limit. Explicit classifications
and maritime tags are separated from name-based candidates; piers, quays,
breakwaters, and docks are labelled components, not counted as separate ports.
Discovery rules are editable; the defaults include English, Hebrew, and Arabic
names. Coverage is limited by the selected release and matching vocabulary.

Running notebook 16 writes `exports/region_ports.geoparquet` by default,
independently of `WRITE_DERIVED`. Set `WRITE_PORTS=False` for a no-export run,
choose another `OUTPUT_PATH`, or explicitly set `OVERWRITE=True` to replace an
existing result. The file preserves complete source geometries and discovery
evidence. The interactive map shows every selected feature or stops at its
explicit `MAP_FEATURE_LIMIT`; that display limit never truncates the export.
The map defaults to offline vectors; choose `BASEMAP_MODE="configured"` for
the internal WMS or `"public_osm"` for public background imagery. Validate with
`python3 tests/check_ports_spark.py --output .artifacts/ports-validation-new`
inside the pinned lab container. This uses generated data and also executes the
complete notebook; use a fresh validation output directory for each run.

Notebook 15 selects all `divisions/division_area` features with
`subtype='country' AND is_land=true`, independently of regional presets.
Source country-level territories, disputed representations, IDs, attributes,
holes, and multipart geometry are retained. Its offline interactive map provides
pan, zoom, and name/code/ID tooltips using every original geometry coordinate,
without simplification, sampling, or clipping. The total displayed coordinate
positions are printed before rendering and shown above the map, including ring
closures and duplicates. Release `2026-07-22.0` contains 219 country features and
5,944,875 positions. `MAP_COORDINATE_LIMIT` defaults to 10,000,000; feature and
coordinate budgets fail explicitly rather than silently omit countries. Raise
the named budget if needed. The water and flight lessons retain their separate
generalized country backgrounds.

Set `S3_OUTPUT_URI` and `WRITE_COUNTRIES=True` in the notebook configuration
cell, or configure `DERIVED_OUTPUT_URI` and `WRITE_DERIVED=true` in the lab
environment. Endpoint, credential, and transport settings use the existing
`S3_*` environment variables; never put credentials in the notebook. Restart
the kernel after changing S3 settings. With no destination, map exploration
still works and export reports the missing configuration. Each enabled export
creates a unique run prefix containing exactly one `countries.geoparquet`, with
full-resolution source geometry, GeoParquet 1.1 metadata, Zstandard compression,
and a bbox covering column. The notebook prints the verified URI and row count.
Run `bash scripts/test-countries-s3.sh` for an isolated generated-data S3 test;
reports are retained under `.artifacts/countries-validation/`.

For local country exports, select `OUTPUT_MODE="local"` in notebook 15 or set
`DERIVED_OUTPUT_MODE=local`, then enable `WRITE_COUNTRIES`/`WRITE_DERIVED`.
The shared `DERIVED_LOCAL_FALLBACK_DIR` must be inside `SEDONA_SCRATCH_DIR`;
use host-mounted directories to retain files after a container exits. Local
mode does not require an S3 destination and never writes to S3.

Notebook 15 also has an **experimental export**, enabled by
`EXPORT_DETAILED_COUNTRIES=True` when country writing is enabled and configured:

```text
detailed country polygon = territorial country polygon ∩ physical land
```

The original land-country polygons can have coarse coastlines even without map
simplification. The experiment matches `division_area` country rows with
`is_territorial=true` to the displayed countries by `division_id`, then intersects
them with `base/land` rows where `subtype='land' AND class='land'`. Territorial
polygons supply administrative extent, including coastal waters; physical land
supplies the detailed coastline. Using the coarse land-country polygon as the
starting boundary would still cut off coastal features outside it. This follows
the source territorial representations and does not resolve disputed coverage.
Physical land is a coastline-based landmass layer: inland water is not separately
subtracted.

Large inputs are subdivided and clipped to globally aligned 0.5° tiles in Sedona.
Physical land is dissolved per tile, then intersected with each territorial source
representation. One Polygon/MultiPolygon row is retained per nonempty source/tile
combination; country codes are not used to merge distinct representations. Tile
seams partition the coverage, with no worldwide dissolve or Python collection.
OverlayNG and RelateNG use full floating-point precision without simplification,
precision reduction, buffering, or automatic repair. Use a fresh notebook kernel.
`DETAILED_COUNTRY_MAX_TILE_COORDINATES` defaults to 2,000,000 before tile operations;
an exceeded guard names affected inputs/tiles and asks to reduce
`DETAILED_COUNTRY_TILE_DEGREES`. Missing territorial matches stop the construction;
empty territorial intersections are reported.

The additional `detailed_countries_experimental.geoparquet` uses a separate unique
run directory under `world-countries-detailed-experimental`, with the same local/S3
destination as the original `countries.geoparquet`. Derived IDs identify pieces;
`territorial_area_id` and `division_id` identify the source country representation.
Rows also carry country code/name, tile ID/size, release, experimental geometry
policy, source attribution, and recomputed bbox. `territorial_sources` retains
source-area attribution; `land_sources` aggregates dataset/license pairs for the
tile's dissolved land. The named source release retains feature-level lineage.
Schema, geometry, counts, bbox, GeoParquet metadata, and complete row fingerprints
are verified after reload. The original country export is unchanged.

The experimental layer is never displayed on the map. Disabling its switch or
country writes skips the extra land scan and construction entirely. Run
`tests/check_detailed_countries_spark.py --output <new-output-directory>` in the
pinned Sedona image for independent geometry and local export fixtures.
`scripts/test-countries-s3.sh` checks both exports against disposable fixture S3.
Full notebook validation expects two exports when the experiment is enabled:

```bash
python3 scripts/validate-notebooks.py --notebooks 15 \
  --run-dir .artifacts/detailed-country-validation/full
```

Full-resolution map validation benefits from a browser with hardware acceleration.
The browser checker accepts `NOTEBOOK_MAP_BROWSER_CHANNEL=msedge` and
`NOTEBOOK_MAP_SOFTWARE_RENDERING=false` when run with native Windows Node/Playwright;
its report records the graphics renderer. `NOTEBOOK_MAP_TIMEOUT_MS` controls the
per-page timeout. The default Linux check uses software rendering, which can be
slow for nearly six million coordinates.

### Full-data local validation of notebooks 10–19

With Podman, the pinned lab image, and the non-secret region settings in `.env`:

```bash
python3 scripts/validate-notebooks.py \
  --release-dir /absolute/path/to/overture/release/2026-07-22.0
```

The runner honors each regional notebook’s preset selection and enables territorial
waters for regional lessons. Worldwide and Road 6 lessons retain their own scopes.
It executes every cell in a fresh, network-disabled
container, reads the source release through a read-only mount, and writes exports,
executed notebooks, HTML maps, logs, effective configuration, source hashes, and
read-back reports below `.artifacts/notebooks-10-16/<run-id>/`. Export verification
compares complete attribute/geometry multisets, including duplicate rows. Browser
checks are a separate step using `scripts/check-notebook-maps.cjs` and Playwright.
Pass the successful attempt directories to the browser checker, for example:

```bash
PLAYWRIGHT_MODULE=/absolute/path/to/node_modules/playwright \
  node scripts/check-notebook-maps.cjs \
  .artifacts/notebooks-10-16/<run-id>/10-attempt-1
```

It retains screenshots and `browser-report.json` beside each map and fails on
rendering, interaction, tooltip, or external-network errors.

Notebooks run sequentially with 12 Spark cores and 48 shuffle partitions. Memory
is capped at 36 GiB per container and 24 GiB for the driver, reduced to leave at
least 6 GiB available to the host. The runner refuses to start below its minimum
memory threshold; close unused kernels before invoking it. Existing services and
exports are not replaced. The scratch budget is a soft 100 GiB check with a
20 GiB free-space reserve, not a filesystem quota.

Use `--notebooks 15 16` to rerun selected lessons and `--run-dir` to retain new
attempts under an existing artifact directory. Every attempt uses a fresh
directory. `--timeout` is a per-cell limit (default 7,200 seconds).
`--ports-map-limit` defaults to 50,000; countries and ports fail if their complete
map exceeds its budget, while other lessons retain their documented display
sampling. Display limits never truncate analytical exports. Notebook defaults
and saved source files are not changed by execution. A failed notebook stops
the invocation and retains its partial outputs and traceback.

Each notebook is stored both as a reviewable `py:percent` source and a standard
`.ipynb`. The `.ipynb` files are generated deterministically by the included
sync script; Jupytext is not required in the air gap.

Notebook 12 is the transportation capstone. It selects Road 6 by the exact
nested route identity `ref="6"` plus Wikidata `Q595131`, then keeps the complete
source segment rows while deriving separate route-range, connector, graph, and
map projections. Its statistics are recomputed for the configured release; the
official 188 km corridor context is deliberately kept separate from full and
route-scoped directional feature lengths. Static and interactive maps remain
offline unless the optional internal WMS is configured, and the lesson never
writes a derivative dataset.

Notebook 13 compares every named preset in `REGION_PRESETS` and the configured
`SMALL_CITIES` on one interactive map. It opens on the selected preset. Each
preset has its own layer and zoom button. The city dropdown fits an individual
city. Hover shows names, codes, and membership across overlapping regions.

Regional notebooks expose `INCLUDE_TERRITORIAL_WATERS = True` and pass it to
`load_settings(include_territorial_waters=...)`. The default uses Overture's
`is_territorial=true` country areas, including land and territorial waters.
Set it to `False` and rerun to use `is_land=true` country areas instead. One
extent is selected; overlapping land and territorial copies are not combined.
Every configured country must resolve in the selected mode. No coastline buffer
or boundary simplification is applied. See the
[Overture division extent definitions](https://docs.overturemaps.org/guides/divisions/).

This notebook setting controls regional filtering, map boundaries, and regional
exports together. City selection stays land-only. Notebook 12 uses it only for
the country-context map; Road 6's analytical scope and worldwide airport
collection remain unchanged. The chosen mode appears in notebook summaries,
the overview map and tooltips, existing derived-data manifests, and notebook 10's
boundary export fields. Native feature schemas and named export layouts stay
unchanged. There is no environment variable or browser toggle for this setting.

Its notebook-local `BASEMAP_MODE` defaults to `"public_osm"`, using the public
[terrestris OpenStreetMap WMS](https://terrestris.de/en/products/free-osm-wms/)
(`https://ows.terrestris.de/osm/service`, `OSM-WMS`, `EPSG:3857`). Browser internet
access is required, and the provider's attribution appears below the map.
Choose `"configured"` to use the existing WMS environment settings and supply
`CONFIGURED_WMS_ATTRIBUTION`, or `"none"` for a background-free offline map.
Background failures leave the boundaries and controls available with a status
message. Other notebooks keep their existing background behavior.

Region and city borders are drawn without geometry simplification throughout
the project. Before each map is drawn, a notification reports the number of
coordinate positions sent to it, with per-layer counts for combined maps.
Interactive maps also show this count above the map; overview visibility toggles
update it. Counts include closing ring coordinates and repeated geometry in
separate visible layers, exclude raster backgrounds, and cover the complete
visible layers rather than only the current viewport. Full detail may take longer
to render. Road and building simplification demonstrations remain separate.

The overview never exports derived datasets.
Its feature limit counts every rendered polygon and city marker, including
countries appearing in both regional layers. If this exceeds `MAP_FEATURE_LIMIT`,
the notebook fails clearly instead of silently excluding configured areas.

## QGIS style packs

The repository includes professional Light Neutral and Dark QGIS styles for
Buildings, Places, Transportation, and all six Base feature types. The pack is
explicitly bound to **Overture schema 1.18.0** and **QGIS 4.2**; other Overture
schema versions are unverified. It operates directly on raw dotted GeoParquet
fields and includes geometry-specific QML variants, offline SVG symbols,
scale-aware labels, a schema validator, and bounded test-data tooling.

See the [schema 1.18.0 QGIS guide](qgis/schema-1.18.0/README.md) before applying
a style. Real-data test extracts and native render evidence stay under ignored
artifacts and are never committed.

## Physical landmass and ocean analysis

Notebook 14 also exports world/regional **GeoPackages** with exact layers and
three complete, tiled, dissolved presentation levels. Enable `WRITE_DERIVED`
and leave `EXPORT_GEOPACKAGE=True`; select `GPKG_SCOPES=("regional",)` for a
smaller first run. Optional dependencies are in `requirements-geopackage.txt`.
Local/S3 routing follows the existing settings. The
[GeoServer deployment manual](docs/geoserver-geopackage.md) covers file placement,
read-only stores, publication, four importable SLD styles, automatic scale-based
detail selection, caching, updates and troubleshooting. GeoPackage tolerances are
angular degrees, and generalized geometry is for presentation. Exact GeoParquet
exports and analytical surface geometry keep their existing contract.
Strict coverage validation is the default. For numerical coastline mismatches,
the notebook provides opt-in `GPKG_PRECISION_GRID_DEGREES` normalization with
reported area, component and hole changes, applied only to generalized layers.

Notebook 14 reads `base/land` with `subtype='land' AND class='land'` and
`base/water` with `subtype='ocean'`. These are coastline-derived physical
surfaces. Inland lakes remain inside the landmass mask; named ocean/sea points,
other water features, land cover, and political territories are not substitutes.
The [Overture water schema](https://docs.overturemaps.org/schema/reference/base/water/)
describes the relationship between these surface classes.

The lesson profiles the configured release and stops if a required class is
absent or selected geometry is invalid. It preserves native worldwide polygon
pieces, then clips a regional copy to the combined bounding rectangle of the
configured country extents. `REGION_PRESET` and `INCLUDE_TERRITORIAL_WATERS`
affect that rectangle only. Intervening ocean and neighboring land inside it
are included. Wrapped or greater-than-180-degree regional rectangles must be
split explicitly; the worldwide dataset retains the original dateline/polar
geometry. Piece counts do not measure the number of continents or oceans.

With `WRITE_DERIVED=true`, the existing output settings create one named file
per scope: `world_surfaces.geoparquet` and `regional_surfaces.geoparquet`, each
under its own unique `<scope>_surfaces/release=<release>/run=<id>/` directory.
S3 remains the default; set `DERIVED_OUTPUT_MODE=local` explicitly for local
output. No single-file export falls back to another target. The final writer
is serial, so the global export needs additional time and disk. The notebook
reports measured bytes and elapsed time rather than predicting its size.

Files contain `surface`, source ID/version/type/filter, original `sources`,
release/URI, scope/extent, geometry policy, `bbox`, and exact `geometry`.
Both scopes recompute their bboxes from geometry; source pruning boxes are
rounded outward and are not exact coordinate extrema.
GeoParquet 1.1 adds `geometry_bbox` covering metadata. No display sampling or
simplification affects GeoParquet exports. Read-back validates the schema, counts,
geometry, bounding boxes, and fingerprints of every row, including provenance.
Missing source attribution is reported and preserved. This derived schema is
an analytical projection, not a replacement for the complete source schemas.

Reload either printed URI later with the same configured Sedona session:

```python
surfaces = spark.read.format("geoparquet").load(saved_uri)
ocean = surfaces.where("surface = 'ocean'")
landmass = surfaces.where("surface = 'landmass'")
# points has a geographic geometry column named point_geometry:
matches = points.join(surfaces, F.expr("ST_Intersects(point_geometry, geometry)"))
```

### Land/water masks including inland water

Notebook 14 also defaults to `EXPORT_LAND_WATER=True`. With `WRITE_DERIVED=true`,
it adds `world_land_water.geoparquet` and `regional_land_water.geoparquet`, each
in its own unique release/run directory using the existing local/S3 settings.
The original landmass/ocean exports and GeoPackages retain their semantics.
Disabling either switch skips the additional worldwide overlay entirely.

The new files use `surface='land'` or `'water'`. All mapped `base/water` polygon
areas except `subtype='physical'` label features count as water: oceans, lakes,
polygon rivers, reservoirs, ponds, canals, pools, and intermittent water. Point
and line exclusions are counted; river lines are never buffered. This describes
mapped water areas, not current water levels. Other land classes such as wetlands
are not inferred to be water. Islands inside lake holes remain land wherever
the coastline-derived land source covers them.

Sedona clips inputs to globally aligned tiles, dissolves each class, and subtracts
water from land. Water takes precedence in source overlaps. There is no geometry
simplification, automatic repair, or filling of source gaps. `LAND_WATER_TILE_DEGREES`
defaults to 2; `LAND_WATER_MAX_TILE_COORDINATES` defaults to 2,000,000. The guard
runs before tile unions and stops with tile diagnostics if exceeded; reduce tile
size rather than dropping features. The world mask is persisted on disk and reused
for exact clipping to the configured regional rectangle, then released after export.
World geometry is never collected into Python. Allow additional scratch space and
processing time for the full water layer and tile intermediates.

Notebook 14 starts the bundled JTS OverlayNG engine in full floating-point
precision, without a precision grid. This avoids legacy-overlay failures on
nearly coincident shorelines. It also enables RelateNG to avoid quadratic
boundary-predicate checks on dense lake coverage. Restart the kernel if it was
already used by a notebook with the older engines. Programmatic callers use
`create_sedona(settings, app_name, overlay_ng=True)` before `build_land_water`.

Rows carry `tile_id`, `surface`, exact `geometry` and `bbox`, tile size, release,
scope, filters, geometry policy, and attribution. `sources` aggregates distinct
dataset/license pairs from the contributing land and water features in each tile;
source counts and missing-attribution counts describe those contributors before
dissolution and regional clipping. These are derived masks, not original entities,
so rows do not claim a single source feature ID. Feature-level lineage remains in
the identified source release. Tile seams partition the coverage without deliberate
area loss. Diagnostics report overlap, footprint changes, empty tiles, and uncovered
area in occupied tiles in square degrees. Each GeoParquet file is verified by exact
attribute/geometry fingerprints after reload, including bbox and metadata checks.

Reload a reported URI and filter `surface = 'water'` to obtain ocean and inland
water together. Run `tests/check_land_water_spark.py --output <new-output-directory>`
inside the pinned Sedona image for independent geometry and local export checks.
`bash scripts/test-surfaces-s3.sh` checks both surface products against disposable
MinIO. Full notebook validation enables land/water export and disables optional
GeoPackage generation, expecting four verified GeoParquet exports:

```bash
python3 scripts/validate-notebooks.py --notebooks 14 \
  --run-dir .artifacts/land-water-validation/full --land-water-tile-degrees 0.5
```

Release `2026-07-22.0` has 2° tiles with over six million input coordinates,
exceeding the default two-million guard. Use `LAND_WATER_TILE_DEGREES=0.5` in
the notebook for that release. The validation flag changes only the execution
copy, retaining the notebook's default and the coordinate guard.

Use bbox pruning before spatial joins where possible. A point on the shared
coast can match both classes; define a boundary tie policy for your analysis.
Use geodesic or equal-area calculations for physical areas. The notebook's
small-window overlap/gap diagnostics use square degrees solely to detect
topology discrepancies, never fill them, and do not certify global coverage.
The world overview classifies the centers of a 2-degree grid (16,200 scalar
results, maximum 20,000). Cell colors represent their centers, not whole-cell
coverage; small islands can disappear. Uncovered/ambiguous centers stay visible.
Regional previews label incomplete samples; white preview space does not imply
absent source data. Feature and coordinate limits apply only to display copies.

Geometry and export regression checks run inside the pinned Sedona runtime:

```bash
python3 tests/check_surfaces_spark.py --output /tmp/surface-check
# With a configured test S3 endpoint and DERIVED_OUTPUT_URI:
python3 tests/check_surfaces_spark.py --output /tmp/surface-check-s3 --s3
# Or start an isolated disposable MinIO fixture using Podman:
bash scripts/test-surfaces-s3.sh
```

These checks include islands, lakes, holes, clipping, gaps/overlap, empty
extracts, invalid geometry, dateline/polar pieces, local/S3 read-back, and
injected permission-denial/interrupted-write failures. Keep attribution from
the source release when reusing or sharing the derived data.

## Start with a local release

1. Copy `.env.example` to `.env`, configure the required geographic scales,
   and adjust the host data path and resources.
2. Start the lab:

   ```bash
   podman-compose --env-file .env up -d
   ```

3. In VS Code, open a notebook and choose **Select Kernel → Existing Jupyter
   Server**, then enter `http://127.0.0.1:8888/lab`.
4. Open the notebooks in numerical order.

The server binds to loopback and deliberately has no token for local use. Do
not expose port 8888 to another host or network.

Stop it with:

```bash
podman-compose --env-file .env down
```

## Start on Windows Docker Desktop with S3-only data

This mode mounts the repository and one disposable scratch directory. It does
not mount or download the Overture release. In PowerShell:

```powershell
Copy-Item .env.windows-s3-airgap.example .env.windows-s3-airgap
New-Item -ItemType Directory -Force C:\sedona-overture-scratch
```

Edit `.env.windows-s3-airgap` with the real `s3a://` release root, endpoint,
region, credentials, and required geographic scales, then start the pinned
image already imported into the air gap:

```powershell
docker compose --env-file .env.windows-s3-airgap `
  -f compose.windows-s3-airgap.yml up -d
```

Open `http://127.0.0.1:8888/lab`. Notebook 00 performs the storage and scratch
preflight, inventories `theme=*/type=*/*.parquet` through Hadoop S3A, and caches
only a small aggregate JSON under the scratch mount. The default inventory
does not calculate remote row counts; set `INVENTORY_INCLUDE_ROW_COUNTS=true`
only when opening every feature-type dataset is intentional.

After interactive setup is proven, execute the two target smoke lessons and a
final scratch check with:

```powershell
./scripts/smoke-notebooks-s3.ps1
```

For a private HTTPS endpoint whose CA is not already trusted by Java, supply a
PKCS12 truststore and add the TLS override:

```powershell
docker compose --env-file .env.windows-s3-airgap `
  -f compose.windows-s3-airgap.yml `
  -f compose.windows-s3-airgap-tls.yml up -d
```

The server is tokenless for local workstation use and is bound only to
loopback. Do not expose port 8888 to another host or network.

## Configuration

Important variables are documented in `.env.example`. In particular:

- `OVERTURE_RELEASE_DIR` is the host directory mounted read-only.
- `OVERTURE_RELEASE_URI` is the path seen by Spark. It may instead be an
  `s3a://...` URI for an S3-compatible store.
- `SEDONA_SPARK_LOCAL_CORES`, `SEDONA_SPARK_DRIVER_MEMORY`, and
  `SEDONA_SPARK_PARTITIONS` control the local Spark session.
- `REGION_PRESETS` is a required JSON list of named country selections. For
  example, `[{"name":"coast","state_codes":["IL","LB"]},{"name":"island","state_codes":["CY"]}]`.
  Each name must be unique. Each list contains one or more distinct two-letter
  Overture country codes. Different presets may overlap or be disjoint.
- `DEFAULT_REGION_PRESET` is the exact name of the preset to use when a
  notebook has no override, for example `island`. To migrate an existing
  `.env`, move the lists from `MEDIUM_STATE_CODES` and `LARGE_REGION_STATE_CODES`
  into named entries in `REGION_PRESETS` and set the default explicitly.
- `SMALL_CITIES` is a required JSON array whose objects contain `name` and
  `state_code`, for example
  `[{"name":"City A","state_code":"AA"}]`. Names match English common names
  exactly. Each city resolves by its own country code, independently of the presets.
- `MEDIUM_SAMPLE_LIMIT`, `SMALL_SAMPLE_LIMIT`, and `MAP_FEATURE_LIMIT`
  separate medium, small, and browser-safe data sizes.
- `WMS_URL` and JSON `WMS_LAYERS` optionally add an internal WMS background to
  all interactive maps. `WMS_SRS` defaults to `EPSG:3857`.
- `SEDONA_SCRATCH_BUDGET_GB` and `SEDONA_SCRATCH_RESERVE_GB` guard the
  namespaced scratch tree before work begins. Docker bind mounts do not expose
  a portable hard per-directory quota, so the lab never claims this is a
  filesystem-enforced limit and never deletes host scratch automatically.
  Local Compose uses `.artifacts/lab` for the interactive lab's inventory cache
  and local exports, keeping retained validation results elsewhere in
  `.artifacts` outside that lab budget. Its default budget is 20 GiB with a
  2 GiB reserve (18 GiB usable); validation runners keep their separate budgets.
- `WRITE_DERIVED` remains false by default. When enabled,
  `DERIVED_OUTPUT_MODE=s3` is the default and uses `DERIVED_OUTPUT_URI`, an S3A
  prefix separate from the immutable release. Set `DERIVED_OUTPUT_MODE=local`
  to write explicitly beneath the Compose-mapped
  `DERIVED_LOCAL_FALLBACK_DIR` instead.

### Select a region within a notebook

Notebooks 01–11, 13, 14, 16, and 17 expose this setting before creating Spark:

```python
REGION_PRESET = None  # Use DEFAULT_REGION_PRESET or enter a name from REGION_PRESETS.
INCLUDE_TERRITORIAL_WATERS = True
settings = load_settings(
    region_preset=REGION_PRESET,
    include_territorial_waters=INCLUDE_TERRITORIAL_WATERS,
)
```

The supplied `sg-id-my` preset selects Singapore (`SG`), Indonesia (`ID`), and
Malaysia (`MY`). Set `REGION_PRESET = "sg-id-my"` to use it in one notebook.

With the supplied configuration, `None` selects `medium`. To override the
default for one notebook, enter a configured name such as `REGION_PRESET = "large"`
and rerun from the configuration cell. After editing `.env`, recreate the lab
container so its notebook kernels receive the new settings.

The supplied large preset retains `IL,XW,XG,XH,XZ,LB,SY,JO` and adds Egypt
(`EG`), Cyprus (`CY`), Turkiye (`TR`), Iraq (`IQ`), Iran (`IR`), Saudi Arabia
(`SA`), Kuwait (`KW`), Bahrain (`BH`), Qatar (`QA`), UAE (`AE`), Oman (`OM`),
Sudan (`SD`), Eritrea (`ER`), Djibouti (`DJ`), Somalia (`SO`), and Yemen (`YE`).
It also includes separately coded Bir Tawil (`XT`), Abyei (`XY`), Abu Musa
(`XM`), and the Tunb islands (`XN`). Codes follow the configured Overture
release, whose country areas must resolve in the selected extent mode for every
selected code.

`settings.region_state_codes` and `settings.region_state_label` describe the
active selection. `settings.region_presets` maps all configured names to their codes.
For compatibility, `ScaleRegions.medium`, `medium_bounds`, lesson `"medium"`
keys, and `MEDIUM_SAMPLE_LIMIT` apply to the selected regional tier for every
preset. City selection and its limits remain unchanged. A larger region does
not increase browser collection limits, but full regional scans and exports
can process substantially more data.

Notebook 10 records the selected codes in its boundary export. Notebook 11
uses `<preset>_state_runways` as its runway dataset name; its airport collection remains worldwide. Notebook 12 retains its
specific Road 6 corridor.

### Windows/WSL resource sizing

Resource limits are layered. The lowest applicable limit determines what
Spark can actually use:

| Layer | Setting | Effect |
| --- | --- | --- |
| WSL or Docker Desktop backend | processors and memory | Maximum resources available to the container engine |
| Compose | `LAB_CONTAINER_CPUS` | Container CPU quota; it does not pin particular CPU cores |
| Compose | `LAB_CONTAINER_MEMORY` | Total container memory, including JVM, Python, native buffers, and filesystem cache |
| Spark | `SEDONA_SPARK_LOCAL_CORES` | `local[N]`, the maximum number of concurrent Spark tasks |
| Spark | `SEDONA_SPARK_DRIVER_MEMORY` | JVM heap only, not total container memory |
| Spark | `SEDONA_SPARK_PARTITIONS` | Shuffle and explicit repartition task count; normally greater than the Spark core count |

For a Windows workstation with 24 physical cores, 32 logical processors, and
64 GB RAM, the following is a balanced starting point when most resources may
be used by the lab. It retains capacity for Windows, WSL services, JVM native
memory, Python, and the filesystem cache:

```ini
# %UserProfile%\.wslconfig, when the container engine uses this WSL2 ceiling
[wsl2]
memory=48GB
processors=28
swap=16GB
localhostForwarding=true
```

```dotenv
LAB_CONTAINER_CPUS=26
LAB_CONTAINER_MEMORY=44g

SEDONA_SPARK_LOCAL_CORES=24
SEDONA_SPARK_DRIVER_MEMORY=30g
SEDONA_SPARK_PARTITIONS=72
```

Twenty-four Spark task threads approximately match the physical-core count;
using all 32 logical processors is unlikely to double CPU-heavy Sedona geometry
throughput. The container receives 26 CPUs so Spark can use 24 while retaining
some scheduling capacity for Jupyter, JVM garbage collection, and supporting
processes. Seventy-two partitions provide three task waves per Spark core,
which helps balance spatial partitions with uneven amounts of work. Notebook
10 explicitly uses this setting when repartitioning road candidates.

The 30 GB Spark setting is the JVM heap inside a 44 GB container, leaving about
14 GB for non-heap and native memory. Setting the heap close to the container
limit can cause the entire container to be OOM-killed instead of producing a
useful Java heap error. WSL's 48 GB ceiling also leaves roughly 16 GB of the
64 GB workstation RAM available to Windows.

An aggressive alternative for an otherwise idle workstation is:

```ini
[wsl2]
memory=52GB
processors=30
swap=16GB
```

```dotenv
LAB_CONTAINER_CPUS=28
LAB_CONTAINER_MEMORY=48g

SEDONA_SPARK_LOCAL_CORES=26
SEDONA_SPARK_DRIVER_MEMORY=34g
SEDONA_SPARK_PARTITIONS=96
```

Use the balanced configuration by default. Adopt the aggressive values only
after checking Windows responsiveness, container memory, JVM garbage
collection, task skew, and spill in the Spark UI. Swap is a failure cushion,
not working memory; sustained swapping means the workload or heap should be
reduced.

Resource settings are established before the Spark context starts. After
changing `.wslconfig`, first stop active WSL workloads and then run
`wsl --shutdown`, which stops all WSL distributions. Recreate the Compose lab
service and start a fresh notebook kernel after changing any container or
Spark resource value. The repository's existing defaults remain deliberately
conservative and are not changed by these recommendations.

For S3-compatible storage, set the endpoint and credentials only in the
ignored `.env.windows-s3-airgap` file. The Sedona 1.9.0 image already contains
the Hadoop S3A and AWS SDK jars, so no online dependency download is needed.
Diagnostics redact both credential values.

## Optional internal WMS background

Interactive maps use an embedded renderer. Except for Notebook 13's explicit
public-background default, they have no public basemap. To place an
air-gap WMS below the bounded Overture vector layers, configure both values:

```dotenv
WMS_URL=https://maps.airgap.example/geoserver/wms
WMS_LAYERS=["workspace:orthophoto"]
WMS_SRS=EPSG:3857
```

Leave both `WMS_URL` and `WMS_LAYERS` unset for a blank background. Layer names
must be the named layers advertised by WMS `GetCapabilities`; multiple names
may be supplied in the JSON array. `WMS_SRS` accepts `EPSG:3857` or
`EPSG:4326`.

The map runs in the workstation browser, so `WMS_URL` must be resolvable and
reachable from that browser rather than only from the container network. The
WMS must allow cross-origin requests from the Jupyter origin, normally
`http://127.0.0.1:8888`. An HTTPS Jupyter page cannot load an HTTP WMS, and a
private WMS CA must be trusted by the workstation browser; the Spark JVM
truststore does not establish browser trust. This integration is deliberately
unauthenticated: do not put credentials in `WMS_URL` or notebook output. Use an
approved same-origin gateway if a future deployment requires authentication.

In a strict air gap, browser traffic should be limited to the Jupyter origin
and the configured WMS origin. The renderer itself does not load CDN scripts,
stylesheets, fonts, worker scripts, or public tiles.

Notebook 08 is read-only unless explicitly enabled. It first creates and
deletes a unique permission marker below the derived prefix. A clean create
denial only falls back to the mapped local directory when the legacy
`ALLOW_LOCAL_DERIVED_FALLBACK=true` switch is explicitly enabled; cleanup
failures or a data write that has already started stop immediately and report
the partial S3 prefix.
Every successful run uses a new directory and is verified by `_SUCCESS` and a
read-back row count, so no previous derivative is overwritten.

Notebook 10 is likewise read-only unless `WRITE_DERIVED=true`. Its default
`DERIVED_OUTPUT_MODE=s3` requires `DERIVED_OUTPUT_URI`; explicit `local` mode
writes beneath the mapped `DERIVED_LOCAL_FALLBACK_DIR`. Neither selected mode
falls back to the other after a write or verification failure. Each successful
unique run prefix contains
exactly `roads.geoparquet`, `roads.csv`, and `boundary.geoparquet`. Spark writes
each format through a temporary one-part directory, promotes the part to the
stable object name, removes Spark metadata, and validates all three objects by
reading them back. Roads GeoParquet has exactly the original physical
transportation segment column structure, without the lab-only `theme` and
`feature_type` labels. Exact boundary intersection removes bbox false positives,
but retained source segments are not clipped: crossing and boundary-touching
LineStrings keep their complete native geometry and original source `bbox`.
`boundary.geoparquet` contains the exact one-row configured country union
used for selection, plus `state_codes`, `include_territorial_waters`, and
`region_extent` metadata fields. Every selected road row is
also written to CSV. Its columns are
controlled by Notebook 10's `CSV_EXPORT_COLUMNS`, which defaults to `road_id`,
`source_segment_id`, `road_class`, and quoted `geometry_wkt`. This serial
finalisation is slower than normal parallel Spark output and should be used
only when downstream consumers require one object per format.

Notebook 11 selects worldwide airport-scale Infrastructure features by an
explicit allowlist of complete-airport classes, excluding related components
such as terminals, runways, taxiways, aprons, gates, heliports, and airstrips.
It retains the complete Infrastructure row and separately selects complete
runway geometries (`subtype=airport`, `class=runway`) that intersect the
selected regional country extent, using bbox pruning before the exact spatial
predicate. Each enabled export has its own unique run prefix containing exactly
one named GeoParquet object: `airports.geoparquet` or `runways.geoparquet`.
Both use GeoParquet 1.1 bbox covering metadata and the same mandatory-S3,
no-local-fallback safety policy as notebook 10. Runway maps are offline and
browser collection is capped by `MAP_FEATURE_LIMIT`.

## Deliberate scale levels

- **Raw:** the complete immutable Overture release.
- **Medium:** the combined configured state-code areas, capped globally by
  `MEDIUM_SAMPLE_LIMIT`.
- **Small:** the exact configured city boundaries, capped globally by
  `SMALL_SAMPLE_LIMIT`.
- **Map:** a further capped projection with only map-relevant columns.

`limit()` makes a bounded teaching sample; it is not a statistically
representative sample. Analysis notebooks say explicitly when a complete
regional count is required and therefore triggers a full Spark action.

## Maintenance and validation

Regenerate `.ipynb` files after editing paired `.py` sources:

```bash
podman run --rm \
  -v "$PWD:/workspace" -w /workspace \
  --entrypoint python3 docker.io/apache/sedona:1.9.0 \
  scripts/sync_notebooks.py --check
```

Run fast structural tests:

```bash
python3 -m unittest discover -s tests -v
```

Check multi-boundary bbox pruning and exact-hit deduplication in the pinned
Sedona runtime:

```bash
podman run --rm --security-opt=no-new-privileges --memory=8g \
  -e PYTHONPATH=/workspace/src:/opt/spark/python \
  -v "$PWD:/workspace:ro" -w /workspace --entrypoint python3 \
  docker.io/apache/sedona:1.9.0@sha256:a1acf172621652c926214259045b2324f75341026dd726db0bef7e21b4205525 \
  tests/check_regions_spark.py
```

Check the synthetic Road 6 route range, exact connector resolution, directed
components, and crossing-without-connectivity case in the same runtime:

```bash
podman run --rm --security-opt=no-new-privileges --memory=8g \
  -e PYTHONPATH=/workspace/src:/opt/spark/python \
  -v "$PWD:/workspace:ro" -w /workspace --entrypoint python3 \
  docker.io/apache/sedona:1.9.0@sha256:a1acf172621652c926214259045b2324f75341026dd726db0bef7e21b4205525 \
  tests/check_road6_spark.py
```

Render only the Windows Compose image reference without printing the
credential-bearing environment:

```powershell
docker compose --env-file .env.windows-s3-airgap `
  -f compose.windows-s3-airgap.yml config --images
```

Run a real configured-scale smoke execution in the already-present air-gap
image after exporting the four required scale variables:

```bash
scripts/smoke-notebooks.sh notebooks/00_environment_and_release.ipynb \
  notebooks/05_divisions.ipynb
```

When the pinned Sedona and MinIO images are already present, validate the S3A
inventory, one GeoParquet read, permission probe, S3 write, and read-back check
without external network access:

```bash
scripts/test-local-s3.sh
```

Executed notebooks go under `.artifacts/executed/`, not into the source
notebooks.

## License

This project is licensed under the [MIT License](LICENSE). Overture data and
its upstream sources retain their own licenses and attribution requirements.
