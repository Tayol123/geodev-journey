"""Tests for the normalized difference indices."""

import numpy as np

from geodev.indices import calculate_ndvi, calculate_ndwi, normalized_difference


def test_ndwi_water_is_positive():
    """Water: green 1000 > NIR 200, so NDWI = 800 / 1200 = 0.667."""
    green = np.array([[1000]], dtype="uint16")
    nir = np.array([[200]], dtype="uint16")
    assert np.isclose(calculate_ndwi(green, nir)[0, 0], 800 / 1200)


def test_ndwi_vegetation_is_negative():
    """Vegetation: NIR 3000 > green 800, so NDWI = -2200 / 3800, which is negative."""
    green = np.array([[800]], dtype="uint16")
    nir = np.array([[3000]], dtype="uint16")
    assert np.isclose(calculate_ndwi(green, nir)[0, 0], -2200 / 3800)


def test_ndvi_uses_normalized_difference():
    """NDVI must equal normalized_difference(nir, red)."""
    red = np.array([[1000, 1500]], dtype="uint16")
    nir = np.array([[3000, 2500]], dtype="uint16")
    assert np.allclose(calculate_ndvi(red, nir), normalized_difference(nir, red))
    