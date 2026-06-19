#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json
import os
import shutil
from pathlib import Path
import geopandas as gpd

RAIZ = Path(__file__).resolve().parent.parent
DIR_GEO = RAIZ / "03_geospatial"
DIR_VISOR = RAIZ / "visor"
DIR_DATOS = DIR_VISOR / "datos"

os.makedirs(DIR_DATOS, exist_ok=True)

INDICADORES_BASE = [
    {"id": "pob_tot", "titulo": "Población Total", "abs": "POB_TOT", "rel": None},
    {"id": "pob_mas", "titulo": "Población Masculina", "abs": "POB_MAS", "rel": None},
    {"id": "pob_fem", "titulo": "Población Femenina", "abs": "POB_FEM", "rel": None},
    {"id": "cob_sal", "titulo": "Cobertura de Salud", "abs": "POB_COBSAL", "rel": "PROP_COBSAL", "color": "#1a9850"},
    {"id": "viv_tot", "titulo": "Viviendas Totales", "abs": "VIV_TOT", "rel": None},
    {"id": "hog_tot", "titulo": "Hogares Totales", "abs": "HOG_TOT", "rel": None},
    {"id": "propietario", "titulo": "Hogares Propietarios", "abs": "HOG_PROPIETARIO", "rel": "PROP_PROPIETARIO", "color": "#1a9850"},
    {"id": "agua_red", "titulo": "Agua de Red", "abs": "HOG_AGUA_RED", "rel": "PROP_AGUA_RED", "color": "#2c7fb8"},
    {"id": "cloaca", "titulo": "Cloacas", "abs": "HOG_CLOACA", "rel": "PROP_CLOACA", "color": "#2c7fb8"},
    {"id": "internet", "titulo": "Internet", "abs": "HOG_INTERNET", "rel": "PROP_INTERNET", "color": "#6a2c91"},
    {"id": "compu", "titulo": "Computadora", "abs": "HOG_COMPU", "rel": "PROP_COMPU", "color": "#6a2c91"},
    {"id": "nbi", "titulo": "NBI", "abs": "HOG_NBI", "rel": "PROP_NBI", "color": "#d73027"},
    {"id": "ipmh1", "titulo": "IPMH: Calidad Constructiva", "abs": "HOG_IPMH1", "rel": None},
    {"id": "ipmh2", "titulo": "IPMH: Hacinamiento", "abs": "HOG_IPMH2", "rel": None},
    {"id": "ipmh3", "titulo": "IPMH: Sin Inodoro", "abs": "HOG_IPMH3", "rel": None},
    {"id": "ipmh4", "titulo": "IPMH: Dependencia Escolar", "abs": "HOG_IPMH4", "rel": None},
    {"id": "ipmh_sev", "titulo": "Privación Severa (IPMH)", "abs": None, "rel": "PROP_IPMH_DEP", "color": "#d73027"}
]

CAPAS_CONFIG = [
    {
        "id": "departamentos",
        "archivo_origen": DIR_GEO / "censo_departamentos.parquet",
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
        "archivo_origen": DIR_GEO / "censo_radios.parquet",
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
    gdf = gpd.read_parquet(config["archivo_origen"])
    if gdf.crs != "EPSG:4326":
        gdf = gdf.to_crs("EPSG:4326")
    
    # Simplificar topología para web
    print(f"   Simplificando geometría (tolerancia: {config['simplificacion']})...")
    gdf.geometry = gdf.geometry.simplify(config["simplificacion"], preserve_topology=True)
    
    # Renombrar columnas para estandarizar el tooltip del frontend
    if 'link_radio' in gdf.columns:
        gdf['nom'] = "Radio " + gdf['link_radio'].astype(str)
        # Extraer el id del departamento de los primeros 5 caracteres de link_radio
        gdf['id_dpto'] = gdf['link_radio'].astype(str).str[:5]
        gdf['extra'] = "Dpto: " + gdf['id_dpto']
    elif 'link_depto' in gdf.columns:
        gdf['nom'] = gdf['nam'] if 'nam' in gdf.columns else gdf['link_depto']
        gdf['id_dpto'] = gdf['link_depto'].astype(str)
        gdf['extra'] = "Provincia: " + gdf['fna'].astype(str).str.split().str[-1] if 'fna' in gdf.columns else ""
    elif 'NOMDPTO' in gdf.columns:
        gdf['nom'] = gdf['NOMDPTO']
        gdf['id_dpto'] = gdf['NOMDPTO']
        gdf['extra'] = "Provincia: " + gdf['PROV'] if 'PROV' in gdf.columns else ""
    else:
        gdf['nom'] = "Unidad Censal"
        gdf['id_dpto'] = ""
        gdf['extra'] = ""

    # Mantener solo las variables requeridas (para achicar tamaño de JSON)
    columnas_mantener = ['nom', 'extra', 'id_dpto', 'geometry']
    for ind in INDICADORES_BASE:
        if ind["abs"] and ind["abs"] in gdf.columns:
            columnas_mantener.append(ind["abs"])
        if ind["rel"] and ind["rel"] in gdf.columns:
            columnas_mantener.append(ind["rel"])
    
    # set para eliminar duplicados de la lista de columnas a mantener
    columnas_mantener = list(set(columnas_mantener))
    gdf = gdf[[c for c in columnas_mantener if c in gdf.columns]]
    
    # Eliminar posibles nulos puros (aunque to_json suele ignorarlos, es más limpio)
    
    json_path = config["archivo_destino"]
    print(f"   Escribiendo {json_path}...")
    
    # Convertir a JSON crudo sin indentación para maximizar compresión y acelerar lectura JS
    with open(json_path, "w", encoding="utf-8") as f:
        f.write(gdf.to_json(drop_id=True))
    
    # Calcular tamaño
    tam_mb = round(os.path.getsize(json_path) / (1024 * 1024), 1)
    config["tam_mb"] = tam_mb
    print(f"   Listo: {tam_mb} MB")
    
    # Asignar indicadores válidos para esta capa
    indicadores_validos = []
    for ind in INDICADORES_BASE:
        valido = {}
        if ind["abs"] and ind["abs"] in gdf.columns:
            valido["abs"] = ind["abs"]
        if ind["rel"] and ind["rel"] in gdf.columns:
            valido["rel"] = ind["rel"]
        
        if valido: # Si al menos una columna existe
            valido["id"] = ind["id"]
            valido["titulo"] = ind["titulo"]
            if "color" in ind: valido["color"] = ind["color"]
            indicadores_validos.append(valido)
            
    config["indicadores"] = indicadores_validos
    
    # Preparar objeto simplificado para el manifest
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
        manifest["capas"].append(meta_capa)
    
    # Escribir manifest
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
