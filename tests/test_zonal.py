"""Tests for the zonal statistics, using a tiny artificial raster with known values."""

import geopandas as gpd
import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box

from geodev.zonal import make_grid, zonal_summary

CRS = "EPSG:32630"


def write_raster(path, data):
    """Write a small float32 GeoTIFF with 10 m pixels, top-left corner at (0, 40)."""
    with rasterio.open(path, "w", driver="GTiff", width=data.shape[1], height=data.shape[0],
                       count=1, dtype="float32", crs=CRS,
                       transform=from_origin(0, 40, 10, 10), nodata=np.nan) as dst:
        dst.write(data.astype("float32"), 1)
    return str(path)


@pytest.fixture
def boundary():
    """A 40 x 40 m square boundary matching the test raster."""
    return gpd.GeoDataFrame(geometry=[box(0, 0, 40, 40)], crs=CRS)


def test_make_grid_creates_four_cells(boundary):
    """A 40 x 40 m area with 20 m cells must give 4 cells of 0.0004 km² each."""
    grid = make_grid(boundary, cell_size=20)
    assert len(grid) == 4
    assert np.allclose(grid["area_km2"], 0.0004)


def test_zonal_means_match_known_values(boundary, tmp_path):
    """Left half of the raster is 0.2, right half 0.6: cell means must match."""
    data = np.array([[0.2, 0.2, 0.6, 0.6]] * 4)
    raster = write_raster(tmp_path / "test.tif", data)
    result = zonal_summary(make_grid(boundary, cell_size=20), raster)

    left = result[result.geometry.centroid.x < 20]
    right = result[result.geometry.centroid.x > 20]
    assert np.allclose(left["value_mean"], 0.2)
    assert np.allclose(right["value_mean"], 0.6)
    assert np.allclose(result["coverage_pct"], 100)


def test_cell_without_data_is_flagged(boundary, tmp_path):
    """A cell whose pixels are all NaN must get coverage 0 % and a NaN mean."""
    data = np.full((4, 4), 0.5)
    data[0:2, 0:2] = np.nan          # top-left cell has no data
    raster = write_raster(tmp_path / "test.tif", data)
    result = zonal_summary(make_grid(boundary, cell_size=20), raster)

    assert (result["coverage_pct"] == 0).sum() == 1
    assert result["value_mean"].isna().sum() == 1
    