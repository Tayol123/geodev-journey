"""Compute NDVI from a multiband GeoTIFF.

Usage:
    python scripts/compute_ndvi.py INPUT OUTPUT --red 3 --nir 7
"""

import argparse

import numpy as np
import rasterio


def calculate_ndvi(red, nir, nodata=None):
    """Return NDVI as a float32 array.

    Pixels that are NoData, or where red + nir is 0, are set to NaN.
    """
    red = red.astype("float32")
    nir = nir.astype("float32")

    valid = (red > 0) & (nir > 0)
    if nodata is not None:
        valid &= (red != nodata) & (nir != nodata)

    ndvi = np.full(red.shape, np.nan, dtype="float32")
    ndvi[valid] = (nir[valid] - red[valid]) / (nir[valid] + red[valid])
    return ndvi


def ndvi_from_file(input_path, output_path, red_band, nir_band):
    """Read a GeoTIFF, compute NDVI and save it as a new GeoTIFF."""
    with rasterio.open(input_path) as src:
        red = src.read(red_band)
        nir = src.read(nir_band)
        profile = src.profile
        nodata = src.nodata

    ndvi = calculate_ndvi(red, nir, nodata)

    profile.update(count=1, dtype="float32", nodata=np.nan, compress="deflate", predictor=3)
    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(ndvi, 1)
        dst.set_band_description(1, "NDVI")

    return ndvi


def main():
    parser = argparse.ArgumentParser(description="Compute NDVI from a multiband GeoTIFF.")
    parser.add_argument("input", help="Path to the input GeoTIFF")
    parser.add_argument("output", help="Path for the output NDVI GeoTIFF")
    parser.add_argument("--red", type=int, default=3, help="Red band number (default: 3)")
    parser.add_argument("--nir", type=int, default=7, help="NIR band number (default: 7)")
    args = parser.parse_args()

    ndvi = ndvi_from_file(args.input, args.output, args.red, args.nir)

    print(f"Valid pixels: {np.count_nonzero(~np.isnan(ndvi)):,}")
    print(f"NDVI min:  {np.nanmin(ndvi):.3f}")
    print(f"NDVI max:  {np.nanmax(ndvi):.3f}")
    print(f"NDVI mean: {np.nanmean(ndvi):.3f}")
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
