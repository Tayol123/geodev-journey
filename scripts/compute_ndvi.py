"""Compute NDVI from a Sentinel-2 GeoTIFF and save it as a new GeoTIFF."""

import numpy as np
import rasterio

# ---- Settings ----
INPUT = "data/nanumba_s2_utm30n.tif"
OUTPUT = "data/nanumba_ndvi.tif"
RED_BAND = 3   # B4 (rasterio counts bands from 1)
NIR_BAND = 7   # B8

# ---- 1. Read the two bands and the metadata ----
with rasterio.open(INPUT) as src:
    red = src.read(RED_BAND).astype("float32")
    nir = src.read(NIR_BAND).astype("float32")
    profile = src.profile
    nodata = src.nodata

# ---- 2. Find valid pixels (inside the district, no division by zero) ----
valid = (red != nodata) & (nir != nodata) & ((nir + red) > 0)

# ---- 3. Compute NDVI only where valid; everything else stays NaN ----
ndvi = np.full(red.shape, np.nan, dtype="float32")
ndvi[valid] = (nir[valid] - red[valid]) / (nir[valid] + red[valid])

print(f"Valid pixels: {valid.sum():,}")
print(f"NDVI min:  {np.nanmin(ndvi):.3f}")
print(f"NDVI max:  {np.nanmax(ndvi):.3f}")
print(f"NDVI mean: {np.nanmean(ndvi):.3f}")

# ---- 4. Save as a new GeoTIFF with the same location and grid ----
profile.update(count=1, dtype="float32", nodata=np.nan, compress="deflate", predictor=3)

with rasterio.open(OUTPUT, "w", **profile) as dst:
    dst.write(ndvi, 1)
    dst.set_band_description(1, "NDVI")

print(f"Saved: {OUTPUT}")
