"""Convert a point from WGS84 (lat/lon) to UTM zone 33N."""

from pyproj import Transformer

# Prague city centre in WGS84 (longitude, latitude)
lon, lat = 14.4208, 50.0880

# EPSG:4326 = WGS84, EPSG:32633 = UTM zone 33N (covers Czechia)
transformer = Transformer.from_crs("EPSG:4326", "EPSG:32633", always_xy=True)
x, y = transformer.transform(lon, lat)

print(f"WGS84:   lon = {lon}, lat = {lat}")
print(f"UTM 33N: x = {x:.1f} m, y = {y:.1f} m")

