"""Build a cloud-free Sentinel-2 composite (red + NIR) for a district straight from STAC."""

import geopandas as gpd
import odc.stac
import rioxarray  # noqa: F401  (adds the .rio tools to xarray)
import xarray as xr
from dask.diagnostics import ProgressBar
from pystac_client import Client

# ---- Settings ----
BOUNDARY = "data/Nanumbasouth/Nanumba_South_boundary_GEE.geojson"
STAC_URL = "https://earth-search.aws.element84.com/v1"
DATES = "2026-01-01/2026-02-28"
MAX_CLOUD = 10                 # percent, per scene
OUTPUT = "data/nanumba_s2_stac_composite.tif"
VALID_SCL = [4, 5, 6, 7]       # vegetation, bare soil, water, unclassified

# ---- 1. Search ----
district = gpd.read_file(BOUNDARY).to_crs(epsg=4326)
bbox = list(district.total_bounds)

items = Client.open(STAC_URL).search(
    collections=["sentinel-2-l2a"],
    bbox=bbox,
    datetime=DATES,
    query={"eo:cloud_cover": {"lt": MAX_CLOUD}},
).item_collection()
print(f"Scenes found: {len(items)}")

# ---- 2. Offset ----
# Earth Search values already match GEE's harmonized data (checked against
# GEE: subtracting the metadata offset made values ~1000 too low), so no shift.
shift = 0

# ---- 3. Build a lazy data cube: one grid, UTM 30N, 10 m, tiles merged per day ----
ds = odc.stac.load(
    items,
    bands=["red", "nir", "scl"],
    bbox=bbox,
    crs="EPSG:32630",
    resolution=10,
    groupby="solar_day",
    chunks={"x": 2048, "y": 2048},
)
print(f"Acquisition dates: {ds.sizes['time']}  |  grid: {ds.sizes['y']} x {ds.sizes['x']} pixels")

# ---- 4. Cloud mask + offset correction ----
clear = ds["scl"].isin(VALID_SCL)
red = ds["red"].astype("float32").where(clear & (ds["red"] > 0)) + shift
nir = ds["nir"].astype("float32").where(clear & (ds["nir"] > 0)) + shift

# ---- 5. Median composite over time, clipped to the district ----
composite = xr.Dataset({
    "red": red.chunk({"time": -1}).median("time"),
    "nir": nir.chunk({"time": -1}).median("time"),
})
composite = composite.rio.write_crs("EPSG:32630").rio.write_nodata(float("nan"))
composite = composite.rio.clip(district.to_crs(epsg=32630).geometry)

# ---- 6. Compute and save (this is where the downloading happens) ----
out = composite.to_dataarray("band").astype("float32")
out.rio.write_nodata(float("nan"), inplace=True)
with ProgressBar():
    out.rio.to_raster(OUTPUT, compress="deflate", tiled=True)

print(f"Saved: {OUTPUT}  (band 1 = red, band 2 = NIR, reflectance x 10000)")
