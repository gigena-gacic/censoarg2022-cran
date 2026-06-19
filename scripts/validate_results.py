import pandas as pd
import geopandas as gpd
import os

def validate_dataset(name, path, expected_rows_approx):
    print(f"\n{'='*50}\nValidating {name}\n{'='*50}")
    if not os.path.exists(path):
        print(f"ERROR: File not found -> {path}")
        return
        
    print(f"Reading file: {path}...")
    # Load using pandas if parquet, or geopandas if gpkg. We know it's a parquet with geometry.
    df = gpd.read_parquet(path)
    
    # 1. Check Row Counts
    rows = len(df)
    print(f"Total Rows: {rows} (Expected ~ {expected_rows_approx})")
    if abs(rows - expected_rows_approx) / expected_rows_approx > 0.1:
        print("  [!] WARNING: Row count deviates by more than 10% from expected!")
        
    # 2. Check for Geometry
    if 'geometry' not in df.columns:
        print("  [!] ERROR: Missing geometry column.")
    else:
        empty_geoms = df['geometry'].is_empty.sum() + df['geometry'].isna().sum()
        print(f"Missing/Empty Geometries: {empty_geoms}")
        
    # 3. Validate Proportions (between 0 and 1)
    prop_cols = [c for c in df.columns if c.startswith('PROP_')]
    print(f"\nChecking Proportions ({len(prop_cols)} columns):")
    for col in prop_cols:
        min_val = df[col].min()
        max_val = df[col].max()
        nulls = df[col].isna().sum()
        out_of_bounds = ((df[col] < 0) | (df[col] > 1)).sum()
        
        status = "OK"
        if nulls > 0 or out_of_bounds > 0:
            status = "WARNING"
            
        print(f"  - {col}: Min={min_val:.3f}, Max={max_val:.3f}, Nulls={nulls}, OutOfBounds={out_of_bounds} -> [{status}]")
        
    # 4. Check base counts
    print(f"\nChecking Base Counts:")
    for col in ['POB_TOT', 'HOG_TOT', 'VIV_TOT']:
        if col in df.columns:
            total = df[col].sum()
            print(f"  - {col}: Total sum = {total:,.0f}")
        else:
            print(f"  - [!] ERROR: Missing column {col}")

if __name__ == '__main__':
    workspace = r"C:\Users\jmeco\Dev\censoarg2022-cran\03_geospatial"
    
    # Validate Departamentos (approx 527)
    validate_dataset(
        "Departamentos (GeoParquet)", 
        os.path.join(workspace, "censo_departamentos.parquet"), 
        527
    )
    
    # Validate Radios (approx 66348)
    validate_dataset(
        "Radios Censales (GeoParquet)", 
        os.path.join(workspace, "censo_radios.parquet"), 
        66348
    )
