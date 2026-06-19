import geopandas as gpd
import glob
import os

path = "C:/Users/jmeco/Dev/censoarg2022-cran/01_raw/cartography/DEPARTAMENTOS"
shp_files = glob.glob(os.path.join(path, "*.shp"))

if shp_files:
    shp_path = shp_files[0]
    print(f"Reading {shp_path}...")
    gdf = gpd.read_file(shp_path)
    print("Columns:", gdf.columns.tolist())
    print("First 5 rows:")
    print(gdf.head())
else:
    print("No shapefile found in", path)
