#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json
import os
import shutil
from pathlib import Path
import geopandas as gpd
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DIR_GEO = RAIZ / "03_geospatial"
DIR_RAW_CART = RAIZ / "01_raw" / "cartography"
DIR_VISOR = RAIZ / "visor"
DIR_DATOS = DIR_VISOR / "datos"

os.makedirs(DIR_DATOS, exist_ok=True)

# Leer diccionario de indicadores exportado por DuckDB
dicc_path = DIR_GEO / "dim_indicadores.csv"
if os.path.exists(dicc_path):
    df_dicc = pd.read_csv(dicc_path)
    # Reconstruir listado basico de indicadores para el frontend
    INDICADORES_BASE = []
    for ind in df_dicc["id_indicador"]:
        # Auto-detect if absolute or relative based on name prefix
        if ind.startswith("PROP_") or ind.startswith("TASA_"):
            INDICADORES_BASE.append({"id": ind.lower(), "titulo": ind.replace("_", " ").title(), "abs": None, "rel": ind})
        else:
            INDICADORES_BASE.append({"id": ind.lower(), "titulo": ind.replace("_", " ").title(), "abs": ind, "rel": None})
else:
    print("dim_indicadores.csv no encontrado, se usarán indicadores vacíos.")
    INDICADORES_BASE = []

CAPAS_CONFIG = [
    {
        "id": "departamentos",
        "shp_origen": DIR_RAW_CART / "DEPARTAMENTOS" / "departamentos_ampliado_utf8.shp",
        "facts_origen": DIR_GEO / "hechos_censales_deptos.parquet",
        "join_shp": "in1",
        "join_facts": "link_depto",
        "archivo_destino": DIR_DATOS / "departamentos.json",
        "url_path": "datos/departamentos.json",
        "titulo": "Departamentos",
        "grupo": "Divisiones",
        "simplificacion": 0.01,
        "carga": "auto",
        "tam_mb": 0
    },
    {
        "id": "radios",
        "shp_origen": DIR_RAW_CART / "RADIOS_2022_V2025-1" / "Radios 2022 v2025-1.shp",
        "facts_origen": DIR_GEO / "hechos_censales_radios.parquet",
        "join_shp": "COD_2022",
        "join_facts": "link_radio",
        "archivo_destino": DIR_DATOS / "radios.json",
        "url_path": "datos/radios.json",
        "titulo": "Radios Censales",
        "grupo": "Censales",
        "simplificacion": 0.0005,
        "carga": "demanda",
        "tam_mb": 0,
        "nota": "66k+ polígonos. Puede demorar unos segundos."
    }
]

def exportar_capa(config):
    print(f"-> Exportando {config['id']}...")
    
    if not os.path.exists(config["shp_origen"]):
        print(f"Shapefile no encontrado: {config['shp_origen']}")
        return None
        
    print("   Leyendo geometrías...")
    gdf = gpd.read_file(config["shp_origen"])
    if gdf.crs != "EPSG:4326":
        gdf = gdf.to_crs("EPSG:4326")
    
    print("   Leyendo y pivoteando métricas censales...")
    facts = pd.read_parquet(config["facts_origen"])
    # Pivot de formato largo (id_indicador, valor) a formato ancho
    wide_facts = facts.pivot(index=config["join_facts"], columns="id_indicador", values="valor").reset_index()
    
    print("   Uniendo geometrías con métricas...")
    gdf = gdf.merge(wide_facts, left_on=config["join_shp"], right_on=config["join_facts"], how="inner")
    
    # Simplificar topología para web
    print(f"   Simplificando geometría (tolerancia: {config['simplificacion']})...")
    gdf.geometry = gdf.geometry.simplify(config["simplificacion"], preserve_topology=True)
    
    # Renombrar columnas para estandarizar el tooltip del frontend
    if 'link_radio' in gdf.columns:
        gdf['nom'] = "Radio " + gdf['link_radio'].astype(str)
        gdf['id_dpto'] = gdf['link_radio'].astype(str).str[:5]
        gdf['extra'] = "Dpto: " + gdf['id_dpto']
    elif 'link_depto' in gdf.columns:
        gdf['nom'] = gdf['nam'] if 'nam' in gdf.columns else gdf['link_depto']
        gdf['id_dpto'] = gdf['link_depto'].astype(str)
        gdf['extra'] = "Provincia: " + gdf['fna'].astype(str).str.split().str[-1] if 'fna' in gdf.columns else ""
    else:
        gdf['nom'] = "Unidad Censal"
        gdf['id_dpto'] = ""
        gdf['extra'] = ""

    # Mantener solo las variables requeridas para achicar JSON
    columnas_mantener = ['nom', 'extra', 'id_dpto', 'geometry']
    for ind in INDICADORES_BASE:
        if ind["abs"] and ind["abs"] in gdf.columns:
            columnas_mantener.append(ind["abs"])
        if ind["rel"] and ind["rel"] in gdf.columns:
            columnas_mantener.append(ind["rel"])
    
    columnas_mantener = list(set(columnas_mantener))
    gdf = gdf[[c for c in columnas_mantener if c in gdf.columns]]
    
    json_path = config["archivo_destino"]
    print(f"   Escribiendo {json_path}...")
    
    with open(json_path, "w", encoding="utf-8") as f:
        f.write(gdf.to_json(drop_id=True))
    
    tam_mb = round(os.path.getsize(json_path) / (1024 * 1024), 1)
    config["tam_mb"] = tam_mb
    print(f"   Listo: {tam_mb} MB")
    
    indicadores_validos = []
    for ind in INDICADORES_BASE:
        valido = {}
        if ind["abs"] and ind["abs"] in gdf.columns:
            valido["abs"] = ind["abs"]
        if ind["rel"] and ind["rel"] in gdf.columns:
            valido["rel"] = ind["rel"]
        
        if valido:
            valido["id"] = ind["id"]
            valido["titulo"] = ind["titulo"]
            if "color" in ind: valido["color"] = ind["color"]
            indicadores_validos.append(valido)
            
    config["indicadores"] = indicadores_validos
    
    return {
        "id": config["id"],
        "titulo": config["titulo"],
        "grupo": config["grupo"],
        "archivo": config["url_path"],
        "carga": config["carga"],
        "tam_mb": config["tam_mb"],
        "nota": config.get("nota", ""),
        "geometria": "poligonos",
        "escala": config["titulo"],
        "indicadores": config["indicadores"]
    }

def generar_visor():
    manifest = {
        "na_color": "#d9d9d9",
        "capas": []
    }
    for config in CAPAS_CONFIG:
        meta_capa = exportar_capa(config)
        if meta_capa:
            manifest["capas"].append(meta_capa)
    
    manifest_path = DIR_DATOS / "manifest.json"
    print(f"Escribiendo {manifest_path}...")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    print("========================================")
    print("CONSTRUYENDO VISOR GEOSPACIAL ESTÁTICO")
    print("========================================")
    generar_visor()
    print("Build exitoso!")

