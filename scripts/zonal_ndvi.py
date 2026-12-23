"""Mean NDVI per 5 km grid cell over a district, with data-coverage check."""

import geopandas as gpd
import numpy as np
import pandas as pd
from rasterstats import zonal_stats
from shapely.geometry import box

# ---- Settings ----
BOUNDARY = "data/Nanumbasouth/Nanumba_South_boundary_GEE.geojson"
NDVI =   "data/nanumba_ndvi_full.tif"
OUTPUT = "data/nanumba_ndvi_grid.gpkg"
MAP = "data/nanumba_ndvi_grid.png"
CELL_SIZE = 5000        # metres (5 km)
MIN_COVERAGE = 50       # % of a cell that must have NDVI data

# ---- 1. Boundary in UTM 30N (same CRS as the NDVI raster) ----
district = gpd.read_file(BOUNDARY).to_crs(epsg=32630)

# ---- 2. Build a square grid over the district's bounding box ----
minx, miny, maxx, maxy = district.total_bounds
cells = []
for x in np.arange(minx, maxx, CELL_SIZE):
    for y in np.arange(miny, maxy, CELL_SIZE):
        cells.append(box(x, y, x + CELL_SIZE, y + CELL_SIZE))
grid = gpd.GeoDataFrame(geometry=cells, crs=district.crs)

# ---- 3. Keep only the parts of the cells inside the district ----
grid = gpd.clip(grid, district).reset_index(drop=True)
grid["cell_id"] = grid.index + 1
grid["area_km2"] = grid.area / 1_000_000

# ---- 4. Zonal statistics: NDVI values inside each cell ----
stats = zonal_stats(grid.geometry, NDVI, stats=["mean", "min", "max", "count"])
stats = pd.DataFrame(stats).rename(columns=lambda c: f"ndvi_{c}")
grid = grid.join(stats)

# ---- 5. Data coverage: how much of each cell has NDVI? ----
covered_km2 = grid["ndvi_count"] * 100 / 1_000_000          # each pixel = 100 m²
grid["coverage_pct"] = (covered_km2 / grid["area_km2"] * 100).round(1)
grid.loc[grid["coverage_pct"] < MIN_COVERAGE, "ndvi_mean"] = np.nan

# ---- 6. Summary ----
print(f"Grid cells:                 {len(grid)}")
print(f"Cells with enough data:     {grid['ndvi_mean'].notna().sum()}")
print(f"Cells flagged (<{MIN_COVERAGE}% data): {grid['ndvi_mean'].isna().sum()}")
print(f"Greenest cell:  #{grid.loc[grid['ndvi_mean'].idxmax(), 'cell_id']} "
      f"(mean NDVI {grid['ndvi_mean'].max():.3f})")
print(f"Driest cell:    #{grid.loc[grid['ndvi_mean'].idxmin(), 'cell_id']} "
      f"(mean NDVI {grid['ndvi_mean'].min():.3f})")

# ---- 7. Save the table + geometry, and a map ----
grid.to_file(OUTPUT)

ax = grid.plot(column="ndvi_mean", cmap="RdYlGn", legend=True,
               edgecolor="grey", linewidth=0.3,
               missing_kwds={"color": "lightgrey", "label": "Not enough data"})
district.boundary.plot(ax=ax, color="black", linewidth=0.8)
ax.set_title("Mean NDVI per 5 km cell – Nanumba South (Jan–Feb 2026)")
ax.set_axis_off()
ax.figure.savefig(MAP, dpi=150, bbox_inches="tight")

print(f"Saved: {OUTPUT} and {MAP}")
