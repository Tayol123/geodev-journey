"""Search Earth Search (STAC) for Sentinel-2 L2A scenes over a district."""

import geopandas as gpd
from pystac_client import Client

# ---- Settings ----
BOUNDARY = "data/Nanumbasouth/Nanumba_South_boundary_GEE.geojson"
STAC_URL = "https://earth-search.aws.element84.com/v1"
COLLECTION = "sentinel-2-l2a"
DATES = "2026-01-01/2026-03-28"
MAX_CLOUD = 5  # percent

# ---- 1. Bounding box of the district (EPSG:4326, as STAC expects) ----
district = gpd.read_file(BOUNDARY).to_crs(epsg=4326)
bbox = list(district.total_bounds)

# ---- 2. Search the catalogue ----
catalog = Client.open(STAC_URL)
search = catalog.search(
    collections=[COLLECTION],
    bbox=bbox,
    datetime=DATES,
    query={"eo:cloud_cover": {"lt": MAX_CLOUD}},
)
items = sorted(search.items(), key=lambda item: item.datetime)

# ---- 3. Report ----
print(f"Found {len(items)} scenes ({DATES}, cloud < {MAX_CLOUD}%)\n")
for item in items:
    date = item.datetime.date()
    cloud = item.properties["eo:cloud_cover"]
    print(f"{date}  cloud {cloud:5.1f}%  {item.id}")
