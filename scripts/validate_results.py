#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Valida la salida del pipeline DuckDB (scripts/04_build_duckdb.py).

El pipeline produce tablas de hechos en formato largo/tidy
(link_*, id_indicador, valor), no GeoParquet ancho. Este validador:
  - cuenta unidades geográficas distintas,
  - verifica que los indicadores PROP_*/TASA_* caigan en 0-100,
  - reporta nulos y totales base (POB_TOT, HOG_TOT, VIV_TOT).
"""
import os
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent.parent
DIR_GEO = RAIZ / "03_geospatial"


def validar_hechos(nombre, path, col_link, unidades_esperadas):
    print(f"\n{'='*50}\nValidando {nombre}\n{'='*50}")
    if not os.path.exists(path):
        print(f"ERROR: archivo no encontrado -> {path}")
        return

    con = duckdb.connect(database=":memory:")
    parquet = str(path).replace("\\", "/")

    # 1. Conteo de unidades geográficas
    unidades = con.execute(
        f"SELECT COUNT(DISTINCT {col_link}) FROM read_parquet('{parquet}')"
    ).fetchone()[0]
    print(f"Unidades geográficas: {unidades} (esperado ~ {unidades_esperadas})")
    if abs(unidades - unidades_esperadas) / unidades_esperadas > 0.1:
        print("  [!] ADVERTENCIA: el conteo se desvía más del 10% de lo esperado.")

    # 2. Indicadores relativos: deben estar en 0-100
    print("\nChequeando indicadores relativos (PROP_/TASA_, rango 0-100):")
    filas = con.execute(
        f"""
        SELECT id_indicador,
               MIN(valor) AS min_v,
               MAX(valor) AS max_v,
               COUNT(*) FILTER (WHERE valor IS NULL) AS nulos,
               COUNT(*) FILTER (WHERE valor < 0 OR valor > 100) AS fuera_rango
        FROM read_parquet('{parquet}')
        WHERE id_indicador LIKE 'PROP_%' OR id_indicador LIKE 'TASA_%'
        GROUP BY id_indicador
        ORDER BY id_indicador
        """
    ).fetchall()
    for ind, min_v, max_v, nulos, fuera in filas:
        estado = "OK" if (nulos == 0 and fuera == 0) else "ADVERTENCIA"
        print(
            f"  - {ind}: Min={min_v:.2f}, Max={max_v:.2f}, "
            f"Nulos={nulos}, FueraDeRango={fuera} -> [{estado}]"
        )

    # 3. Totales base
    print("\nChequeando totales base:")
    for ind in ("POB_TOT", "HOG_TOT", "VIV_TOT"):
        total = con.execute(
            f"""
            SELECT SUM(valor) FROM read_parquet('{parquet}')
            WHERE id_indicador = '{ind}'
            """
        ).fetchone()[0]
        if total is None:
            print(f"  - [!] ERROR: indicador faltante {ind}")
        else:
            print(f"  - {ind}: suma total = {total:,.0f}")


if __name__ == "__main__":
    validar_hechos(
        "Departamentos (tabla de hechos)",
        DIR_GEO / "hechos_censales_deptos.parquet",
        "link_depto",
        514,
    )
    validar_hechos(
        "Radios Censales (tabla de hechos)",
        DIR_GEO / "hechos_censales_radios.parquet",
        "link_radio",
        66348,
    )
