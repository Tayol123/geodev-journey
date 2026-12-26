# geodev-journey
![Tests](https://github.com/rknagbija/geodev-journey/actions/workflows/tests.yml/badge.svg)
My path from remote sensing researcher to geospatial software developer.
1 hour a day, starting 21 December 2026.
## Installation

```bash
git clone https://github.com/rknagbija/geodev-journey.git
cd geodev-journey
pip install -e .
```

Compute NDVI from any multiband GeoTIFF:

```bash
geodev-ndvi input.tif output.tif --red 3 --nir 7
```

## Log
- Day 1 (21 Dec 2026): Installed Git, VS Code and Miniforge; created the geodev environment; made my first commit.
- Day 2 (21 Dec 2026): Learned git status, log, diff and .gitignore.
- Day 3 (21 Dec 2026): Learned branches; wrote my first pyproj script (WGS84 to UTM).
- Day 4 (22 Dec 2026): Opened and merged my first pull request.
- Day 5 (22 Dec 2026): Exported Sentinel-2 for my district from GEE; used gdalinfo, gdallocationinfo and gdalwarp to reproject to UTM 30N and convert Float64 to UInt16 (444 MB → 170 MB).
- Day 6 (22 Dec 2026): Wrote my first rasterio script: NDVI for my home district (mean 0.30, ~1,688 km²).
- Day 7 (22 Dec 2026): Refactored the NDVI script into functions with a command-line interface (argparse); wrote my first pytest tests.
- Day 8 (23 Dec 2026): Set up GitHub Actions CI to run my tests automatically on every push and pull request.
- Day 9 (23 Dec 2026): Used geopandas and rasterstats for zonal statistics: mean NDVI per 5 km grid cell (103 cells). Note: the NDVI raster covers ~94% of the district; 7 eastern cells are flagged for insufficient data.
- Day 10 (23 Dec 2026): Searched Earth Search (STAC) for Sentinel-2 L2A scenes over my district with pystac-client: 66 scenes (<5% cloud, Jan–Mar 2026) across 6 tiles in UTM zones 30 and 31. part 2 of day 1o is loading the pixels from the cloud
- Day 10 (23 Dec 2026): Searched STAC (Earth Search) and built a cloud-free Sentinel-2 composite for the full district with odc-stac and dask, straight from the cloud. Found and fixed three silent bugs (negative reflectance, wrong offset, NoData) by checking results against GEE and the district area. Full-district NDVI: mean 0.311 over 1,793 km²; all 103 grid cells now covered.
- Day 11 (24 Dec 2026): Turned the NDVI code into an installable Python package (`geodev`) with pyproject.toml, an editable install and a `geodev-ndvi` command-line tool.
- Day 12 (25 Dec 2026): Added environment.yml for one-command setup; turned zonal statistics into a general `geodev-zonal` tool (any boundary, raster CRS, pixel size and cell size) with tests on an artificial raster. Package version 0.2.0.
- Day 13 (25 Dec 2026): Explored the full-district NDVI in a Jupyter notebook: statistics, histogram, data-driven colour stretch, area per vegetation class and the zonal grid; interpreted patterns with local knowledge (seasonal farmland, towns along the main road, sacred groves).
- Day 14 (26 Dec 2026): Review quiz (5/6). Added NDWI via a shared `normalized_difference` function (DRY), a general `geodev-index` command, and NDWI tests; `geodev-ndvi` kept for backward compatibility. Package version 0.3.0.








