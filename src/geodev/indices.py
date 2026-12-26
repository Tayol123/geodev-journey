"""Normalized difference spectral indices (NDVI, NDWI) for multiband rasters.

Usage:
    geodev-index INPUT OUTPUT --index ndvi --red 3 --nir 7
    geodev-index INPUT OUTPUT --index ndwi --green 2 --nir 7
"""

import argparse

import numpy as np
import rasterio


def normalized_difference(a, b, nodata=None):
    """Return (a - b) / (a + b) as a float32 array.

    Pixels that are NoData, or where a or b is not positive, are set to NaN.
    """
    a = a.astype("float32")
    b = b.astype("float32")

    valid = (a > 0) & (b > 0)
    if nodata is not None:
        valid &= (a != nodata) & (b != nodata)

    result = np.full(a.shape, np.nan, dtype="float32")
    result[valid] = (a[valid] - b[valid]) / (a[valid] + b[valid])
    return result


def calculate_ndvi(red, nir, nodata=None):
    """NDVI = (NIR - Red) / (NIR + Red). High for green vegetation."""
    return normalized_difference(nir, red, nodata)


def calculate_ndwi(green, nir, nodata=None):
    """NDWI = (Green - NIR) / (Green + NIR). Positive for open water."""
    return normalized_difference(green, nir, nodata)


# Which bands each index needs, in the order (a, b) of the formula
INDICES = {
    "ndvi": ("nir", "red"),
    "ndwi": ("green", "nir"),
}


def index_from_file(input_path, output_path, index, bands):
    """Read the bands an index needs, compute it and save it as a GeoTIFF.

    `bands` maps band roles to band numbers, e.g. {"green": 2, "red": 3, "nir": 7}.
    """
    role_a, role_b = INDICES[index]
    with rasterio.open(input_path) as src:
        a = src.read(bands[role_a])
        b = src.read(bands[role_b])
        profile = src.profile
        nodata = src.nodata

    result = normalized_difference(a, b, nodata)

    profile.update(count=1, dtype="float32", nodata=np.nan, compress="deflate", predictor=3)
    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(result, 1)
        dst.set_band_description(1, index.upper())

    return result


def main():
    parser = argparse.ArgumentParser(description="Compute a normalized difference index.")
    parser.add_argument("input", help="Path to the input multiband GeoTIFF")
    parser.add_argument("output", help="Path for the output index GeoTIFF")
    parser.add_argument("--index", choices=sorted(INDICES), required=True,
                        help="Which index to compute")
    parser.add_argument("--green", type=int, default=2, help="Green band number (default: 2)")
    parser.add_argument("--red", type=int, default=3, help="Red band number (default: 3)")
    parser.add_argument("--nir", type=int, default=7, help="NIR band number (default: 7)")
    args = parser.parse_args()

    bands = {"green": args.green, "red": args.red, "nir": args.nir}
    result = index_from_file(args.input, args.output, args.index, bands)

    valid = result[~np.isnan(result)]
    name = args.index.upper()
    print(f"Valid pixels:  {valid.size:,}")
    print(f"{name} min:    {valid.min():.3f}")
    print(f"{name} max:    {valid.max():.3f}")
    print(f"{name} mean:   {valid.mean():.3f}")
    print(f"Pixels > 0:    {(valid > 0).mean() * 100:.1f}%")
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
    