# 🌊 Sea Lens Marine Lab — Backend Sample

> A sample of the backend powering **[Sea Lens Marine Lab](https://sealenslabs.com)** — a live, interactive ocean data platform integrating real-time marine APIs, geospatial data pipelines, and physics-based ocean simulators.

This repository showcases the FastAPI backend architecture, ocean data routing, and async engineering patterns used in production. The full codebase is private.

---

## 🔭 What is Sea Lens Marine Lab?

Sea Lens Marine Lab is a full-stack ocean intelligence platform built for students, educators, and researchers. It combines:

- **Live Ocean Data Dashboard** — real-time wave height, SST, wave period, and current velocity across 50+ global stations, sourced from NOAA, Copernicus (CMEMS), Open-Meteo, and NASA MODIS
- **Interactive Ocean Zone Explorer** — all 5 pelagic zones (epipelagic → hadalpelagic) with resident organisms at each depth
- **Physics-based Simulators** — tides (lunar/solar gravity), thermohaline circulation, wave propagation, upwelling systems
- **Live Instrument Feed** — streaming ARGO float, NOAA buoy, CMEMS satellite, and NASA MODIS events
- **Geospatial Tools** — AIS vessel tracking, bathymetric mapping, coastal risk analysis
- **Gamified Learning Modules** — Place the Five Oceans, Sail with the Tide, Build a Marine Food Web, Go Diving

**Live platform:** [sealenslabs.com](https://sealenslabs.com)

---

## 🗂️ This Sample: `ocean.py`

This file is the core marine data router. It demonstrates:

| Pattern | Implementation |
|---|---|
| Async HTTP with `httpx` | Non-blocking requests to Open-Meteo Marine API |
| Concurrent bulk fetching | `asyncio.gather()` fires 50+ requests simultaneously |
| GeoJSON export | Converts station registry to FeatureCollection for map rendering |
| Regional filtering | Case-insensitive region lookup with proper 404 handling |
| Shared client pooling | Single `AsyncClient` shared across all concurrent tasks |
| FastAPI query params | Typed `Query()` parameters with descriptions |

---

## ⚙️ Tech Stack

**Backend**
- [FastAPI](https://fastapi.tiangolo.com/) — async REST API framework
- [httpx](https://www.python-httpx.org/) — async HTTP client
- [GeoPandas](https://geopandas.org/) + [Shapely](https://shapely.readthedocs.io/) — geospatial data processing
- [asyncio](https://docs.python.org/3/library/asyncio.html) — concurrent task execution
- PostgreSQL — primary database
- DigitalOcean — deployment

**Frontend** *(separate private repo)*
- React + Vite
- Leaflet / MapLibre GL — interactive map
- Recharts — time-series visualisation

**Data Sources**
- [Open-Meteo Marine API](https://open-meteo.com/en/docs/marine-weather-api) — wave & SST forecasts
- [Copernicus Marine Service (CMEMS)](https://marine.copernicus.eu/) — satellite composites
- [NOAA Buoy Network](https://www.ndbc.noaa.gov/) — in-situ buoy observations
- [NASA MODIS-Aqua](https://modis.gsfc.nasa.gov/) — chlorophyll & SST imagery
- [Argo Float Program](https://argo.ucsd.edu/) — deep ocean temperature & salinity

---

## 🚀 API Endpoints

All routes are prefixed with `/api/v1/data`.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/marine` | Live 24-hr marine forecast for a coordinate |
| `GET` | `/marine/bulk` | Concurrent fetch across all 50+ preset stations |
| `GET` | `/locations` | Full station registry |
| `GET` | `/locations/{region}` | Filter stations by ocean basin |
| `GET` | `/locations/geojson` | GeoJSON FeatureCollection for map rendering |

### Example Request

```bash
# Get live marine data for Lagos Coast
curl "https://sealenslabs.com/api/v1/data/marine?latitude=6.5&longitude=3.3"
```

```bash
# Get all Atlantic Ocean stations
curl "https://sealenslabs.com/api/v1/data/locations/Atlantic"
```

### Example Response (`/marine`)

```json
{
  "hourly": {
    "time": ["2026-05-30T00:00", "2026-05-30T01:00", ...],
    "sea_surface_temperature": [28.4, 28.3, ...],
    "wave_height": [1.2, 1.1, ...],
    "wave_period": [8.5, 8.4, ...],
    "wave_direction": [215.0, 218.0, ...],
    "ocean_current_velocity": [0.34, 0.35, ...]
  }
}
```

---

## 🌍 Station Coverage

50+ preset monitoring stations across 6 ocean regions:

| Region | Example Stations |
|---|---|
| Africa | Lagos Coast, Gulf of Guinea, Cape Town, Mombasa |
| Atlantic | N. Atlantic, Caribbean Sea, Bay of Biscay, Labrador Sea |
| Indian | Arabian Sea, Bay of Bengal, Maldives, Somali Basin |
| Pacific | Mariana Trench, Great Barrier Reef, Bering Sea, Hawaii |
| Europe | Mediterranean Sea, North Sea, Baltic Sea, Black Sea |
| Polar | Arctic Ocean, Weddell Sea, Ross Sea Antarctica |

---

## ⚡ Architecture Note: Why `asyncio.gather()`?

The `/marine/bulk` endpoint needs to fetch data for 50+ locations. A naive sequential implementation would take ~50 seconds. Using `asyncio.gather()` with a shared `httpx.AsyncClient`, all requests fire concurrently and complete in ~2–3 seconds:

```python
# Sequential — slow (~50s)
for loc in PRESET_LOCATIONS:
    data = await fetch(loc)

# Concurrent — fast (~2-3s)
tasks = [fetch_single_location(client, loc) for loc in PRESET_LOCATIONS]
results = await asyncio.gather(*tasks)
```

The shared client also handles TCP connection pooling, avoiding the overhead of opening a new connection per request.

---

## 👤 Author

**Habeeb Adekunle** — Ocean Data Engineer · Backend Developer · ML Engineer

Marine Science graduate (University of Lagos), IMARest member, two-time research intern at NIMET's Marine Meteorology Unit.

- 🌐 [sealenslabs.com](https://sealenslabs.com)
- 💼 [LinkedIn](https://linkedin.com/in/habeeb-adekunle)
- 🐙 [GitHub](https://github.com/Adekunle-Habeeb)
- 📧 adekunle22taiwo@gmail.com