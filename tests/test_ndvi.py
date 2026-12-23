"""Tests for the NDVI calculation."""

import numpy as np

from scripts.compute_ndvi import calculate_ndvi


def test_known_value():
    """NIR 3000 and red 1000 should give NDVI 0.5."""
    red = np.array([[1000]], dtype="uint16")
    nir = np.array([[3000]], dtype="uint16")
    ndvi = calculate_ndvi(red, nir)
    assert np.isclose(ndvi[0, 0], 0.5)


def test_water_is_negative_not_wrapped():
    """Red > NIR (water) must give a negative NDVI, not a UInt16 wrap-around."""
    red = np.array([[1200]], dtype="uint16")
    nir = np.array([[800]], dtype="uint16")
    ndvi = calculate_ndvi(red, nir)
    assert np.isclose(ndvi[0, 0], -0.2)


def test_nodata_becomes_nan():
    """Pixels marked as NoData must become NaN; valid pixels keep their value."""
    red = np.array([[0, 1000]], dtype="uint16")
    nir = np.array([[0, 3000]], dtype="uint16")
    ndvi = calculate_ndvi(red, nir, nodata=0)
    assert np.isnan(ndvi[0, 0])
    assert np.isclose(ndvi[0, 1], 0.5)


def test_negative_reflectance_is_masked():
    """Negative reflectance (e.g. dark water after offset correction) must become NaN."""
    red = np.array([[-10.0, 1000.0]], dtype="float32")
    nir = np.array([[12.0, 3000.0]], dtype="float32")
    ndvi = calculate_ndvi(red, nir)
    assert np.isnan(ndvi[0, 0])
    assert np.isclose(ndvi[0, 1], 0.5)
    