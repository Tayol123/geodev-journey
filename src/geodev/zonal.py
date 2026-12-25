"""Zonal statistics of a raster over a regular square grid covering a boundary.

Usage:
    geodev-zonal BOUNDARY RASTER OUTPUT --cell-size 5000 --min-coverage 50 --map map.png
"""

import argparse

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterstats import zonal_stats
from shapely.geometry import box


def make_grid(boundary, cell_size):
    """Return a square grid (GeoDataFrame) clipped to the boundary.

    The boundary must be in a projected CRS with metre units.
    """
    minx, miny, maxx, maxy = boundary.total_bounds
    cells = [
        box(x, y, x + cell_size, y + cell_size)
        for x in np.arange(minx, maxx, cell_size)
        for y in np.arange(miny, maxy, cell_size)
    ]
    grid = gpd.GeoDataFrame(geometry=cells, crs=boundary.crs)
    grid = gpd.clip(grid, boundary).reset_index(drop=True)
    grid["cell_id"] = grid.index + 1
    grid["area_km2"] = grid.area / 1_000_000
    return grid


def zonal_summary(grid, raster_path, min_coverage=50):
    """Add mean, min, max, pixel count and data coverage (%) of the raster to each cell.

    Cells with less than `min_coverage` % valid pixels get a NaN mean.
    """
    with rasterio.open(raster_path) as src:
        pixel_area_km2 = abs(src.res[0] * src.res[1]) / 1_000_000

    stats = zonal_stats(grid.geometry, raster_path, stats=["mean", "min", "max", "count"])
    stats = pd.DataFrame(stats).rename(columns=lambda c: f"value_{c}")
    result = grid.join(stats)

    covered_km2 = result["value_count"] * pixel_area_km2
    result["coverage_pct"] = (covered_km2 / result["area_km2"] * 100).round(1)
    result.loc[result["coverage_pct"] < min_coverage, "value_mean"] = np.nan
    return result


def main():
    parser = argparse.ArgumentParser(
        description="Zonal statistics of a raster over a square grid covering a boundary."
    )
    parser.add_argument("boundary", help="Boundary file (GeoJSON, GeoPackage, shapefile...)")
    parser.add_argument("raster", help="Single-band raster, e.g. an NDVI GeoTIFF")
    parser.add_argument("output", help="Output GeoPackage (.gpkg)")
    parser.add_argument("--cell-size", type=float, default=5000,
                        help="Grid cell size in metres (default: 5000)")
    parser.add_argument("--min-coverage", type=float, default=50,
                        help="Minimum %% of valid pixels per cell (default: 50)")
    parser.add_argument("--map", help="Optional path for a PNG map")
    args = parser.parse_args()

    with rasterio.open(args.raster) as src:
        raster_crs = src.crs
    if not raster_crs.is_projected:
        raise SystemExit("The raster must be in a projected CRS with metre units (e.g. UTM).")

    boundary = gpd.read_file(args.boundary).to_crs(raster_crs)
    grid = make_grid(boundary, args.cell_size)
    result = zonal_summary(grid, args.raster, args.min_coverage)
    result.to_file(args.output)

    valid = result["value_mean"].notna()
    print(f"Grid cells:             {len(result)}")
    print(f"Cells with enough data: {valid.sum()}")
    print(f"Cells flagged:          {(~valid).sum()}")
    if valid.any():
        best = result.loc[result["value_mean"].idxmax()]
        worst = result.loc[result["value_mean"].idxmin()]
        print(f"Highest mean: cell #{best['cell_id']} ({best['value_mean']:.3f})")
        print(f"Lowest mean:  cell #{worst['cell_id']} ({worst['value_mean']:.3f})")
    print(f"Saved: {args.output}")

    if args.map:
        ax = result.plot(column="value_mean", cmap="RdYlGn", legend=True,
                         edgecolor="grey", linewidth=0.3,
                         missing_kwds={"color": "lightgrey", "label": "Not enough data"})
        boundary.boundary.plot(ax=ax, color="black", linewidth=0.8)
        ax.set_axis_off()
        ax.figure.savefig(args.map, dpi=150, bbox_inches="tight")
        print(f"Saved map: {args.map}")


if __name__ == "__main__":
    main()
    