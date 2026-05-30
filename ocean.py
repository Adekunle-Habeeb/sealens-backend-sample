"""
ocean.py — Marine Data Router
==============================
Provides REST endpoints for real-time and bulk ocean data retrieval,
GeoJSON export, and location filtering across 50+ global marine stations.

Data source: Open-Meteo Marine API (https://marine-api.open-meteo.com)
Variables  : Wave height, SST, wave direction, wave period, current velocity
"""

import httpx
from fastapi import APIRouter, Query, HTTPException
import geopandas as gpd
from shapely.geometry import Point
from fastapi.responses import JSONResponse
import asyncio


router = APIRouter(prefix="/data", tags=["ocean"])

# ── API Configuration ──────────────────────────────────────────────────────────
MARINE_API = "https://marine-api.open-meteo.com/v1/marine"

# Comma-separated list of hourly variables requested from Open-Meteo Marine API.
# These cover the core physical oceanographic parameters used across the platform.
VARIABLES = "wave_height,sea_surface_temperature,wave_direction,wave_period,ocean_current_velocity"


# ── Single Location Endpoint ───────────────────────────────────────────────────

@router.get("/marine")
async def get_marine_data(
    latitude:  float = Query(..., description="Latitude of the target ocean location"),
    longitude: float = Query(..., description="Longitude of the target ocean location"),
    timezone:  str   = Query("auto", description="Timezone for returned hourly timestamps (default: auto-detect)"),
):
    """
    Fetch 24-hour hourly marine forecast data for a given coordinate.

    Returns wave height, SST, wave direction, wave period, and current velocity
    from the Open-Meteo Marine API. Used by the Ocean Data Dashboard when a user
    clicks a map marker to load live data for a specific station.

    Raises HTTP 502 if the upstream API is unavailable.
    """
    params = {
        "latitude":      latitude,
        "longitude":     longitude,
        "hourly":        VARIABLES,
        "timezone":      timezone,
        "forecast_days": 1,   # 24-hour window is sufficient for the live dashboard
    }

    async with httpx.AsyncClient() as client:
        res = await client.get(MARINE_API, params=params, timeout=10)

    if res.status_code != 200:
        raise HTTPException(status_code=502, detail="Marine API error")

    return res.json()


# ── Preset Station Registry ────────────────────────────────────────────────────
# 50+ hand-curated ocean monitoring stations covering all major ocean basins.
# Each entry includes a human-readable name, coordinates, and regional grouping.
# Regions are used for colour-coding on the map and for the /locations/{region} filter.

PRESET_LOCATIONS = [

    # ── Africa ────────────────────────────────────────────────────────────────
    { "name": "Lagos Coast",          "latitude":  6.5,   "longitude":   3.3,   "region": "Africa" },
    { "name": "Gulf of Guinea",       "latitude":  1.0,   "longitude":   3.0,   "region": "Africa" },
    { "name": "Cape Verde",           "latitude": 16.0,   "longitude": -24.0,   "region": "Africa" },
    { "name": "Dakar, Senegal",       "latitude": 14.7,   "longitude": -17.4,   "region": "Africa" },
    { "name": "Cape Town",            "latitude": -34.0,  "longitude":  18.5,   "region": "Africa" },
    { "name": "Mombasa, Kenya",       "latitude": -4.0,   "longitude":  39.7,   "region": "Africa" },
    { "name": "Horn of Africa",       "latitude": 11.5,   "longitude":  51.0,   "region": "Africa" },
    { "name": "Mozambique Channel",   "latitude": -17.0,  "longitude":  42.0,   "region": "Africa" },

    # ── Atlantic Ocean ────────────────────────────────────────────────────────
    { "name": "Canary Islands",       "latitude": 28.1,   "longitude": -15.4,   "region": "Atlantic" },
    { "name": "N. Atlantic",          "latitude": 40.0,   "longitude": -30.0,   "region": "Atlantic" },
    { "name": "Bermuda Triangle",     "latitude": 27.0,   "longitude": -71.0,   "region": "Atlantic" },
    { "name": "Caribbean Sea",        "latitude": 15.0,   "longitude": -75.0,   "region": "Atlantic" },
    { "name": "Gulf of Mexico",       "latitude": 25.0,   "longitude": -90.0,   "region": "Atlantic" },
    { "name": "Azores",               "latitude": 38.5,   "longitude": -28.0,   "region": "Atlantic" },
    { "name": "S. Atlantic",          "latitude": -30.0,  "longitude": -15.0,   "region": "Atlantic" },
    { "name": "Bay of Biscay",        "latitude": 46.0,   "longitude":  -5.0,   "region": "Atlantic" },
    { "name": "Strait of Gibraltar",  "latitude": 36.0,   "longitude":  -5.5,   "region": "Atlantic" },
    { "name": "Labrador Sea",         "latitude": 57.0,   "longitude": -53.0,   "region": "Atlantic" },

    # ── Indian Ocean ──────────────────────────────────────────────────────────
    { "name": "Indian Ocean",         "latitude": -10.0,  "longitude":  70.0,   "region": "Indian" },
    { "name": "Arabian Sea",          "latitude": 15.0,   "longitude":  65.0,   "region": "Indian" },
    { "name": "Bay of Bengal",        "latitude": 15.0,   "longitude":  88.0,   "region": "Indian" },
    { "name": "Maldives",             "latitude":  4.0,   "longitude":  73.5,   "region": "Indian" },
    { "name": "Seychelles",           "latitude": -4.6,   "longitude":  55.5,   "region": "Indian" },
    { "name": "Andaman Sea",          "latitude": 13.0,   "longitude":  97.0,   "region": "Indian" },
    { "name": "Somali Basin",         "latitude":  5.0,   "longitude":  55.0,   "region": "Indian" },
    { "name": "Perth, Australia",     "latitude": -32.0,  "longitude": 112.0,   "region": "Indian" },

    # ── Pacific Ocean ─────────────────────────────────────────────────────────
    { "name": "Coral Sea",            "latitude": -18.0,  "longitude": 152.0,   "region": "Pacific" },
    { "name": "Great Barrier Reef",   "latitude": -18.3,  "longitude": 147.7,   "region": "Pacific" },
    { "name": "Philippine Sea",       "latitude": 15.0,   "longitude": 130.0,   "region": "Pacific" },
    { "name": "South China Sea",      "latitude": 14.0,   "longitude": 114.0,   "region": "Pacific" },
    { "name": "Mariana Trench",       "latitude": 11.3,   "longitude": 142.2,   "region": "Pacific" },
    { "name": "Hawaii",               "latitude": 21.0,   "longitude":-157.0,   "region": "Pacific" },
    { "name": "Galapagos Islands",    "latitude": -0.5,   "longitude": -91.0,   "region": "Pacific" },
    { "name": "Tasman Sea",           "latitude": -40.0,  "longitude": 160.0,   "region": "Pacific" },
    { "name": "Bering Sea",           "latitude": 58.0,   "longitude":-175.0,   "region": "Pacific" },
    { "name": "Sea of Japan",         "latitude": 40.0,   "longitude": 135.0,   "region": "Pacific" },
    { "name": "N. Pacific",           "latitude": 45.0,   "longitude":-160.0,   "region": "Pacific" },
    { "name": "Easter Island",        "latitude": -27.1,  "longitude": -109.4,  "region": "Pacific" },

    # ── Mediterranean & European Seas ─────────────────────────────────────────
    { "name": "Mediterranean Sea",    "latitude": 36.0,   "longitude":  14.0,   "region": "Europe" },
    { "name": "Aegean Sea",           "latitude": 38.0,   "longitude":  25.0,   "region": "Europe" },
    { "name": "Adriatic Sea",         "latitude": 43.0,   "longitude":  15.0,   "region": "Europe" },
    { "name": "Black Sea",            "latitude": 43.0,   "longitude":  34.0,   "region": "Europe" },
    { "name": "North Sea",            "latitude": 56.0,   "longitude":   3.0,   "region": "Europe" },
    { "name": "Norwegian Sea",        "latitude": 68.0,   "longitude":   5.0,   "region": "Europe" },
    { "name": "Baltic Sea",           "latitude": 58.0,   "longitude":  19.0,   "region": "Europe" },
    { "name": "English Channel",      "latitude": 50.5,   "longitude":  -1.5,   "region": "Europe" },

    # ── Polar Regions ─────────────────────────────────────────────────────────
    { "name": "Arctic Ocean",         "latitude": 80.0,   "longitude":   0.0,   "region": "Polar" },
    { "name": "Greenland Sea",        "latitude": 75.0,   "longitude": -10.0,   "region": "Polar" },
    { "name": "Ross Sea, Antarctica", "latitude": -75.0,  "longitude": 180.0,   "region": "Polar" },
    { "name": "Weddell Sea",          "latitude": -72.0,  "longitude": -45.0,   "region": "Polar" },
    { "name": "Beaufort Sea",         "latitude": 73.0,   "longitude":-140.0,   "region": "Polar" },
]


# ── GeoJSON Export ─────────────────────────────────────────────────────────────

@router.get("/locations/geojson")
async def get_locations_geojson():
    """
    Export all preset stations as a GeoJSON FeatureCollection.

    Used by the React frontend to render map markers via Leaflet/MapLibre.
    Each feature carries name and region as properties for tooltip rendering
    and colour-coding by ocean basin.
    """
    features = [
        {
            "type": "Feature",
            "properties": {
                "name":   loc["name"],
                "region": loc["region"],
            },
            "geometry": {
                "type":        "Point",
                # GeoJSON spec requires [longitude, latitude] order
                "coordinates": [loc["longitude"], loc["latitude"]],
            },
        }
        for loc in PRESET_LOCATIONS
    ]

    return {"type": "FeatureCollection", "features": features}


# ── Bulk Fetch Helper ──────────────────────────────────────────────────────────

async def fetch_single_location(client: httpx.AsyncClient, loc: dict) -> dict:
    """
    Fetch marine data for a single location using a shared async HTTP client.

    Designed to be called concurrently via asyncio.gather() in get_bulk_marine().
    Sharing the client across tasks avoids the overhead of opening a new TCP
    connection for every location.

    Returns a dict pairing the original location metadata with its API response,
    so the caller can correlate results without re-mapping by index.
    """
    params = {
        "latitude":      loc["latitude"],
        "longitude":     loc["longitude"],
        "hourly":        VARIABLES,
        "timezone":      "auto",
        "forecast_days": 1,
    }

    res  = await client.get(MARINE_API, params=params)
    data = res.json()

    return {"location": loc, "data": data}


# ── Bulk Marine Data Endpoint ──────────────────────────────────────────────────

@router.get("/marine/bulk")
async def get_bulk_marine():
    """
    Concurrently fetch marine data for all 50+ preset stations in a single request.

    Uses asyncio.gather() to fire all HTTP requests simultaneously rather than
    sequentially, reducing total response time from ~50s to ~2–3s depending on
    network latency. A shared httpx.AsyncClient with a 20s timeout handles
    connection pooling across all concurrent tasks.

    Used by the Live Feed view to populate the instrument stream table on page load.
    """
    async with httpx.AsyncClient(timeout=20) as client:
        tasks = [fetch_single_location(client, loc) for loc in PRESET_LOCATIONS]
        results = await asyncio.gather(*tasks)

    return {"results": results}


# ── Location Registry Endpoints ────────────────────────────────────────────────

@router.get("/locations")
async def get_preset_locations():
    """
    Return the full list of preset ocean monitoring stations.

    Called on page load by the frontend to populate the map markers and
    the location selector dropdown. Results are stable (no external API call),
    so the frontend caches this response for the session.
    """
    return {"locations": PRESET_LOCATIONS}


@router.get("/locations/{region}")
async def get_locations_by_region(region: str):
    """
    Filter preset stations by ocean basin / region.

    Valid regions: Africa, Atlantic, Indian, Pacific, Europe, Polar
    Matching is case-insensitive. Returns HTTP 404 if the region is not found.

    Example: GET /data/locations/Atlantic
    """
    filtered = [
        loc for loc in PRESET_LOCATIONS
        if loc["region"].lower() == region.lower()
    ]

    if not filtered:
        raise HTTPException(
            status_code=404,
            detail=f"No locations found for region: {region}"
        )

    return {"region": region, "locations": filtered}