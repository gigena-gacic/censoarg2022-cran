import os
import pandas as pd
import geopandas as gpd
import numpy as np

def aggregate_province(prov_dir):
    parquet_files = [f for f in os.listdir(prov_dir) if f.endswith("_PO_VP.parquet")]
    if not parquet_files:
        print(f"No PO_VP.parquet file found in {prov_dir}")
        return None, None
        
    parquet_path = os.path.join(prov_dir, parquet_files[0])
    print(f"\nProcessing {parquet_path}...")
    
    # Read the necessary columns
    cols = [
        "idprov_2", "idpto_6", "idfrac_7", "idradio_8", 
        "p02_0", "clave_hogar", "nbi_tot_7", "ipmh_4", "clave_vivienda",
        "h24a_9", "h24c_11", "h13_10", "h18_3", "h22_7", "p19_4"
    ]
    df = pd.read_parquet(parquet_path, columns=cols)
    
    # Create the link codes
    df["link_radio"] = df["idprov_2"] + df["idpto_6"] + df["idfrac_7"] + df["idradio_8"]
    df["link_depto"] = df["idprov_2"] + df["idpto_6"]
    
    # Agrupar las 15 comunas de CABA (02xxx) en un único departamento (02000)
    df.loc[df["link_depto"].str.startswith("02"), "link_depto"] = "02000"
    
    def process_level(level_col):
        print(f"  Calculating {level_col} aggregates...")
        
        # --- Person-Level Aggregates ---
        p_agg = df.groupby(level_col).agg(
            POB_TOT=(level_col, "count"),
            POB_MAS=("p02_0", lambda x: (x == "2" if df["p02_0"].dtype == object else x == 2).sum()),
            POB_FEM=("p02_0", lambda x: (x == "1" if df["p02_0"].dtype == object else x == 1).sum()),
            POB_COBSAL=("p19_4", lambda x: (x == "1" if df["p19_4"].dtype == object else x == 1).sum())
        ).reset_index()
        
        p_agg["PROP_COBSAL"] = (p_agg["POB_COBSAL"] / p_agg["POB_TOT"]).replace({np.inf: 0, np.nan: 0})
        
        # --- Household-Level Aggregates ---
        hh_df = df.drop_duplicates(subset=["clave_hogar"])
        
        nbi_val = "1" if hh_df["nbi_tot_7"].dtype == object else 1
        val_1 = "1" if hh_df["h24a_9"].dtype == object else 1
        
        hh_agg = hh_df.groupby(level_col).agg(
            HOG_TOT=("clave_hogar", "count"),
            HOG_NBI=("nbi_tot_7", lambda x: (x == nbi_val).sum()),
            HOG_IPMH1=("ipmh_4", lambda x: (x == "1" if hh_df["ipmh_4"].dtype == object else x == 1).sum()),
            HOG_IPMH2=("ipmh_4", lambda x: (x == "2" if hh_df["ipmh_4"].dtype == object else x == 2).sum()),
            HOG_IPMH3=("ipmh_4", lambda x: (x == "3" if hh_df["ipmh_4"].dtype == object else x == 3).sum()),
            HOG_IPMH4=("ipmh_4", lambda x: (x == "4" if hh_df["ipmh_4"].dtype == object else x == 4).sum()),
            HOG_INTERNET=("h24a_9", lambda x: (x == val_1).sum()),
            HOG_COMPU=("h24c_11", lambda x: (x == val_1).sum()),
            HOG_AGUA_RED=("h13_10", lambda x: (x == val_1).sum()),
            HOG_CLOACA=("h18_3", lambda x: (x == val_1).sum()),
            HOG_PROPIETARIO=("h22_7", lambda x: (x == val_1).sum())
        ).reset_index()
        
        # Proportions
        hh_agg["PROP_NBI"] = (hh_agg["HOG_NBI"] / hh_agg["HOG_TOT"]).replace({np.inf: 0, np.nan: 0})
        hh_agg["PROP_IPMH_DEP"] = ((hh_agg["HOG_IPMH2"] + hh_agg["HOG_IPMH3"] + hh_agg["HOG_IPMH4"]) / hh_agg["HOG_TOT"]).replace({np.inf: 0, np.nan: 0})
        hh_agg["PROP_INTERNET"] = (hh_agg["HOG_INTERNET"] / hh_agg["HOG_TOT"]).replace({np.inf: 0, np.nan: 0})
        hh_agg["PROP_COMPU"] = (hh_agg["HOG_COMPU"] / hh_agg["HOG_TOT"]).replace({np.inf: 0, np.nan: 0})
        hh_agg["PROP_AGUA_RED"] = (hh_agg["HOG_AGUA_RED"] / hh_agg["HOG_TOT"]).replace({np.inf: 0, np.nan: 0})
        hh_agg["PROP_CLOACA"] = (hh_agg["HOG_CLOACA"] / hh_agg["HOG_TOT"]).replace({np.inf: 0, np.nan: 0})
        hh_agg["PROP_PROPIETARIO"] = (hh_agg["HOG_PROPIETARIO"] / hh_agg["HOG_TOT"]).replace({np.inf: 0, np.nan: 0})
        
        # --- Dwelling-Level Aggregates ---
        dw_df = df.drop_duplicates(subset=["clave_vivienda"])
        dw_agg = dw_df.groupby(level_col).agg(
            VIV_TOT=("clave_vivienda", "count")
        ).reset_index()
        
        # --- Merge All ---
        merged = pd.merge(p_agg, hh_agg, on=level_col, how="outer")
        merged = pd.merge(merged, dw_agg, on=level_col, how="outer")
        merged = merged.fillna(0)
        
        return merged
        
    return process_level("link_radio"), process_level("link_depto")

def main():
    workspace = r"c:\Users\jmeco\Dev\censoarg2022-cran"
    processed_dir = os.path.join(workspace, "02_processed", "provincias")
    shp_radios = os.path.join(workspace, "01_raw", "cartography", "RADIOS_2022_V2025-1", "Radios 2022 v2025-1.shp")
    shp_deptos = os.path.join(workspace, "01_raw", "cartography", "DEPARTAMENTOS", "departamentos_ampliado_utf8.shp")
    output_dir = os.path.join(workspace, "03_geospatial")
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    all_radios = []
    all_deptos = []
    
    # Process all provinces
    for prov_folder in os.listdir(processed_dir):
        prov_path = os.path.join(processed_dir, prov_folder)
        if os.path.isdir(prov_path):
            r_agg, d_agg = aggregate_province(prov_path)
            if r_agg is not None:
                all_radios.append(r_agg)
                all_deptos.append(d_agg)
                
    if not all_radios:
        print("No aggregated data created. Exiting.")
        return
        
    # Consolidate and join RADIOS
    df_radios = pd.concat(all_radios, ignore_index=True)
    df_radios.to_csv(os.path.join(output_dir, "censo_tabulado_radios.csv"), index=False)
    if os.path.exists(shp_radios):
        print(f"\nJoining Radios... {len(df_radios)} rows")
        gdf_r = gpd.read_file(shp_radios)
        gdf_r = gdf_r.merge(df_radios, left_on="COD_2022", right_on="link_radio", how="inner")
        gdf_r.to_file(os.path.join(output_dir, "censo_radios.gpkg"), driver="GPKG")
        gdf_r.to_parquet(os.path.join(output_dir, "censo_radios.parquet"))
    else:
        print(f"Warning: Radio shapefile not found at {shp_radios}")
        
    # Consolidate and join DEPTOS
    df_deptos = pd.concat(all_deptos, ignore_index=True)
    df_deptos.to_csv(os.path.join(output_dir, "censo_tabulado_departamentos.csv"), index=False)
    if os.path.exists(shp_deptos):
        print(f"\nJoining Departamentos... {len(df_deptos)} rows")
        gdf_d = gpd.read_file(shp_deptos)
        gdf_d = gdf_d.merge(df_deptos, left_on="in1", right_on="link_depto", how="inner")
        gdf_d.to_file(os.path.join(output_dir, "censo_departamentos.gpkg"), driver="GPKG")
        gdf_d.to_parquet(os.path.join(output_dir, "censo_departamentos.parquet"))
    else:
        print(f"Warning: Departamento shapefile not found at {shp_deptos}")
        
    print("\nProcess completed successfully!")

if __name__ == "__main__":
    main()
