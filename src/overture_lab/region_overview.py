"""Bounded display preparation for configured region presets and cities."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .config import WmsSettings
from .regions import resolve_scale_regions
from .visualize import build_interactive_deck, collect_geodataframe

if TYPE_CHECKING:
    from geopandas import GeoDataFrame
    from .config import LabSettings
    from pyspark.sql import SparkSession


PUBLIC_OSM_WMS = WmsSettings(
    url="https://ows.terrestris.de/osm/service",
    layers=("OSM-WMS",),
    srs="EPSG:3857",
)
PUBLIC_OSM_ATTRIBUTION = (
    "© OpenStreetMap contributors, © Natural Earth Data, "
    "© GEBCO Bathymetric Compilation Group 2019, © terrestris"
)
REGION_COLORS = ([121, 73, 177], [46, 139, 87], [52, 112, 178], [180, 66, 100])
CITY_COLOR = [230, 126, 34]


def overview_basemap(mode: str, configured: WmsSettings | None, attribution: str = ""):
    if mode == "public_osm":
        return PUBLIC_OSM_WMS, PUBLIC_OSM_ATTRIBUTION
    if mode == "none":
        return None, ""
    if mode == "configured":
        if configured is None:
            raise ValueError("BASEMAP_MODE='configured' requires WMS_URL and WMS_LAYERS")
        return configured, attribution
    raise ValueError("BASEMAP_MODE must be 'public_osm', 'configured', or 'none'")


def check_overview_limit(counts: dict[str, int], limit: int) -> int:
    """Count every rendered polygon and marker, including overlapping groups."""
    total = sum(counts.values())
    if total > limit:
        raise ValueError(
            f"Region overview needs {total} features but MAP_FEATURE_LIMIT={limit}. "
            "Increase MAP_FEATURE_LIMIT to show every configured area; "
            "no areas have been silently omitted. Counts: " + str(counts)
        )
    return total


def _map_bounds(gdf) -> list[list[float]]:
    xmin, ymin, xmax, ymax = (float(value) for value in gdf.total_bounds)
    return [[xmin, ymin], [xmax, ymax]]


@dataclass
class RegionOverview:
    presets: dict[str, "GeoDataFrame"]
    selected_preset: str
    cities: "GeoDataFrame"
    markers: list[dict]
    city_views: list[dict]
    counts: dict[str, int]
    extent_label: str


def prepare_region_overview(
    spark: "SparkSession", settings: "LabSettings",
) -> RegionOverview:
    """Resolve the union once and count each polygon in every layer that draws it."""
    import shapely
    from pyspark.sql import functions as F

    memberships: dict[str, list[str]] = {}
    for name, codes in settings.region_presets.items():
        for code in codes:
            memberships.setdefault(code, []).append(name)
    regions = resolve_scale_regions(spark, settings, state_codes=tuple(memberships))
    countries = regions.medium
    area_counts = {row.country: row["count"] for row in countries.groupBy("country").count().collect()}
    counts = {
        f"region: {name}": sum(area_counts[code] for code in codes)
        for name, codes in settings.region_presets.items()
    }
    counts.update(city_areas=regions.small.count(), city_markers=len(settings.small_cities))
    check_overview_limit(counts, settings.map_feature_limit)

    country_display = countries.select(
        "country",
        F.coalesce(F.element_at("names.common", F.lit("en")),
                   F.col("names.primary"), F.col("country")).alias("display_name"),
        "geometry",
    )
    countries_gdf = collect_geodataframe(
        country_display, settings.map_feature_limit, ["country", "display_name"]
    )
    countries_gdf["membership"] = countries_gdf["country"].map(
        {code: ", ".join(names) for code, names in memberships.items()}
    )
    countries_gdf["extent"] = settings.region_extent_label
    presets = {name: countries_gdf[countries_gdf["country"].isin(codes)]
               for name, codes in settings.region_presets.items()}
    city_display = regions.small.select(
        "division_id", "country", "geometry",
    )
    cities_gdf = collect_geodataframe(
        city_display, settings.map_feature_limit, ["division_id", "country"]
    )
    specs = dict(zip(regions.small_division_ids, settings.small_cities, strict=True))
    cities_gdf["display_name"] = cities_gdf["division_id"].map(
        lambda division_id: specs[division_id].name
    )
    cities_gdf["membership"] = "Small cities"
    cities_gdf["extent"] = "Land only"
    markers, city_views = [], []
    for division_id, city in specs.items():
        parts = cities_gdf[cities_gdf["division_id"] == division_id]
        point = shapely.union_all(parts.geometry).representative_point()
        markers.append({
            "position": [point.x, point.y], "division_id": division_id,
            "display_name": city.name, "country": city.state_code,
            "membership": "Small cities",
            "extent": "Land only",
        })
        city_views.append({
            "id": division_id, "label": f"{city.name} ({city.state_code})",
            "bounds": _map_bounds(parts),
        })
    return RegionOverview(
        presets, settings.region_preset, cities_gdf, markers, city_views, counts,
        settings.region_extent_label,
    )


def build_region_overview_deck(overview: RegionOverview, *, wms: WmsSettings | None = None):
    """Return the map and control metadata for the embedded HTML renderer."""
    import pydeck as pdk

    layers, groups = [], []
    views = {}
    frames = []
    for index, (name, frame) in enumerate(overview.presets.items()):
        label = f"region {name}"
        views[label] = _map_bounds(frame)
        frames.append((f"region-{index}", label, frame, REGION_COLORS[index % len(REGION_COLORS)]))
    frames.append(("cities", "Small cities", overview.cities, CITY_COLOR))
    for group, label, frame, color in frames:
        layer_id = f"overview-{group}"
        layers.append(pdk.Layer(
            "GeoJsonLayer", frame.__geo_interface__, id=layer_id,
            pickable=True, stroked=True, filled=True,
            get_fill_color=color + [60],
            get_line_color=color + [230],
            line_width_min_pixels=1.5,
        ))
        groups.append({"id": group, "label": label, "layer_ids": [layer_id], "color": color})
    layers.append(pdk.Layer(
        "ScatterplotLayer", overview.markers, id="overview-city-markers",
        pickable=True, filled=True, stroked=True,
        get_position="position", get_radius=1, radius_min_pixels=7,
        get_fill_color=CITY_COLOR + [255],
        get_line_color=[90, 40, 0, 255], line_width_min_pixels=1,
    ))
    groups[-1]["layer_ids"].append("overview-city-markers")
    if wms is not None:
        groups.append({"id": "background", "label": "WMS background", "layer_ids": ["airgap-wms-background"]})
    bounds = views[f"region {overview.selected_preset}"]
    deck = build_interactive_deck(
        layers,
        pdk.ViewState(longitude=(bounds[0][0] + bounds[1][0]) / 2,
                      latitude=(bounds[0][1] + bounds[1][1]) / 2, zoom=3),
        wms=wms,
        tooltip={"text": "{display_name}\nCode: {country}\n{membership}\nExtent: {extent}"},
    )
    controls = {"groups": groups,
                "description": f"Country extent: {overview.extent_label}. Cities: land only.",
                "views": views, "initial_bounds": bounds,
                "cities": overview.city_views}
    return deck, controls
