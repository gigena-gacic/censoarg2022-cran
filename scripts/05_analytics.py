#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Capa analítica del visor (Horizonte 2).

Post-procesa los GeoJSON ya generados por `generar_visor.py` (que contienen
geometría + indicadores censales) y agrega análisis de segundo orden:

  1. IVS — Índice de Vulnerabilidad Social: índice compuesto 0-100 a partir de
     varios indicadores normalizados por rango percentil (robusto a sesgo/outliers
     y a las distintas unidades de cada variable). Pesos configurables abajo.
  2. IVS_PCTL — percentil nacional del IVS (posición relativa de la unidad).
  3. Getis-Ord Gi* — autocorrelación espacial del IVS para detectar clusters
     (hot-spots / cold-spots) estadísticamente significativos. Misma taxonomía
     HH/HHH/LL/LLL/NS que urban-intel (engine/spatial.py).

Metodología consistente con C:/Users/jmeco/Dev/urban-intel:
  - normalización por percentil + combinación ponderada (índice compuesto),
  - pesos espaciales por k vecinos más cercanos (análogo al k-ring de H3),
  - Gi* con z-score analítico y umbrales de significancia 90/95/99%.

Se corre DESPUÉS de `generar_visor.py`. Es idempotente: reescribe las columnas
analíticas y registra los indicadores en `manifest.json` sin duplicar.

Uso:  python scripts/05_analytics.py
"""
import json
import math
from pathlib import Path

import numpy as np
from shapely.geometry import shape

try:
    from scipy.spatial import cKDTree
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "Falta scipy. Instalá las dependencias:  pip install -r requirements.txt"
    ) from exc

RAIZ = Path(__file__).resolve().parent.parent
DIR_DATOS = RAIZ / "visor" / "datos"

# ---------------------------------------------------------------------------
# Configuración del Índice de Vulnerabilidad Social (IVS)
# ---------------------------------------------------------------------------
# Cada componente: (columna, signo, peso).
#   signo = +1 -> más alto = más vulnerable (se usa el percentil directo).
#   signo = -1 -> más alto = menos vulnerable (se invierte: 100 - percentil).
# Los pesos se renormalizan automáticamente para sumar 1.
IVS_COMPONENTES = [
    ("PROP_NBI",           +1, 1.0),  # Necesidades Básicas Insatisfechas
    ("PROP_IPMH_DEP",      +1, 1.0),  # Privación material (IPMH 2/3/4)
    ("PROP_HACINADOS",     +1, 1.0),  # Hacinamiento crítico
    ("PROP_VIV_PREC",      +1, 1.0),  # Vivienda precaria
    ("PROP_SIN_COBSAL",    +1, 1.0),  # Sin cobertura de salud
    ("TASA_INFORMALIDAD",  +1, 1.0),  # Informalidad laboral
    ("PROP_AGUA_RED",      -1, 1.0),  # (falta de) agua de red
    ("PROP_CLOACA",        -1, 1.0),  # (falta de) cloaca
]

KNN = 8          # vecinos más cercanos para los pesos espaciales (incluye self aparte)
CAPAS = ["departamentos", "radios"]

# Paleta y orden de categorías Getis-Ord (para referencia del frontend).
GI_CATEGORIAS = ["HHH", "HH", "H", "NS", "L", "LL", "LLL", "ND"]


def rank_promedio(a):
    """Rangos con promedio en empates (equivalente a scipy.stats.rankdata 'average')."""
    sorter = np.argsort(a, kind="mergesort")
    inv = np.empty(len(a), dtype=np.intp)
    inv[sorter] = np.arange(len(a))
    a_sorted = a[sorter]
    obs = np.concatenate(([True], a_sorted[1:] != a_sorted[:-1]))
    dense = obs.cumsum()[inv]
    count = np.concatenate((np.flatnonzero(obs), [len(a)]))
    return 0.5 * (count[dense] + count[dense - 1] + 1)


def percentil_rank(valores, valido):
    """Percentil 0-100 (Hazen) entre las unidades válidas; NaN en el resto."""
    out = np.full(valores.shape, np.nan)
    v = valores[valido]
    n = v.size
    if n == 0:
        return out
    ranks = rank_promedio(v)
    out[valido] = (ranks - 0.5) / n * 100.0
    return out


def getis_ord_gi(x, coords, valido, k=KNN):
    """Gi* (Getis-Ord) con z-score analítico y pesos binarios por k vecinos + self.

    Replica engine/spatial.py de urban-intel: pesos binarios sobre la vecindad
    (acá k vecinos más cercanos por centroide) incluyendo la propia unidad.
    """
    n = int(valido.sum())
    z = np.full(x.shape, np.nan)
    cat = np.array(["ND"] * x.shape[0], dtype=object)
    if n < 8:
        return z, cat

    idx = np.flatnonzero(valido)
    pts = coords[idx]
    xv = x[idx].astype(float)

    x_bar = xv.mean()
    s = xv.std()  # desviación poblacional
    if s == 0:
        cat[idx] = "NS"
        z[idx] = 0.0
        return z, cat

    kk = min(k, n - 1)
    tree = cKDTree(pts)
    # k+1 porque el primer vecino es uno mismo
    _, vecinos = tree.query(pts, k=kk + 1)
    if vecinos.ndim == 1:
        vecinos = vecinos[:, None]

    # Suma local incluyendo self (los pesos son binarios = 1).
    suma_local = xv[vecinos].sum(axis=1)
    w = vecinos.shape[1]  # cantidad de pesos = k vecinos + self

    # Gi* = (Σ w·x - X̄·Σw) / (S · sqrt[(n·Σw² - (Σw)²)/(n-1)])
    denom = s * math.sqrt((n * w - w * w) / (n - 1))
    gi_z = (suma_local - x_bar * w) / denom if denom > 0 else np.zeros(n)

    z[idx] = gi_z
    cat[idx] = [clasificar_gi(v) for v in gi_z]
    return z, cat


def clasificar_gi(zv):
    """Categoría de cluster según el z-score (normal, dos colas)."""
    if zv >= 2.58:
        return "HHH"   # hot-spot 99%
    if zv >= 1.96:
        return "HH"    # hot-spot 95%
    if zv >= 1.65:
        return "H"     # hot-spot 90%
    if zv <= -2.58:
        return "LLL"   # cold-spot 99%
    if zv <= -1.96:
        return "LL"    # cold-spot 95%
    if zv <= -1.65:
        return "L"     # cold-spot 90%
    return "NS"


def procesar_capa(nombre):
    path = DIR_DATOS / f"{nombre}.json"
    if not path.exists():
        print(f"  [!] {path.name} no encontrado, se omite.")
        return None

    print(f"-> Analizando {nombre}...")
    with open(path, encoding="utf-8") as f:
        gj = json.load(f)
    feats = gj["features"]
    n = len(feats)
    print(f"   {n:,} unidades")

    # Matriz de componentes y centroides.
    comp_cols = [c for c, _, _ in IVS_COMPONENTES]
    signos = np.array([s for _, s, _ in IVS_COMPONENTES], dtype=float)
    pesos = np.array([w for _, _, w in IVS_COMPONENTES], dtype=float)
    pesos = pesos / pesos.sum()

    M = np.full((n, len(comp_cols)), np.nan)
    coords = np.full((n, 2), np.nan)
    for i, ft in enumerate(feats):
        props = ft["properties"]
        for j, col in enumerate(comp_cols):
            v = props.get(col)
            if isinstance(v, (int, float)) and math.isfinite(v):
                M[i, j] = v
        try:
            c = shape(ft["geometry"]).centroid
            coords[i] = (c.x, c.y)
        except Exception:
            pass

    # Unidad válida = tiene todos los componentes y un centroide.
    valido = np.all(np.isfinite(M), axis=1) & np.all(np.isfinite(coords), axis=1)
    print(f"   {int(valido.sum()):,} unidades con datos completos para el IVS")

    # IVS = media ponderada de los percentiles direccionales de cada componente.
    ivs = np.full(n, np.nan)
    pctl_comp = np.full_like(M, np.nan)
    for j in range(len(comp_cols)):
        p = percentil_rank(M[:, j], valido)
        if signos[j] < 0:
            p = 100.0 - p
        pctl_comp[:, j] = p
    ivs[valido] = (pctl_comp[valido] * pesos).sum(axis=1)

    ivs_pctl = percentil_rank(ivs, valido)
    gi_z, gi_cat = getis_ord_gi(ivs, coords, valido)

    # Inyectar en las propiedades.
    for i, ft in enumerate(feats):
        p = ft["properties"]
        if valido[i]:
            p["IVS"] = round(float(ivs[i]), 1)
            p["IVS_PCTL"] = round(float(ivs_pctl[i]), 1)
            p["GI_Z"] = round(float(gi_z[i]), 2)
        else:
            p["IVS"] = None
            p["IVS_PCTL"] = None
            p["GI_Z"] = None
        p["GI_CAT"] = gi_cat[i]

    with open(path, "w", encoding="utf-8") as f:
        json.dump(gj, f, ensure_ascii=False)

    # Resumen de clusters.
    cats, counts = np.unique(gi_cat[valido], return_counts=True)
    resumen = dict(zip(cats.tolist(), counts.tolist()))
    hot = resumen.get("HH", 0) + resumen.get("HHH", 0)
    cold = resumen.get("LL", 0) + resumen.get("LLL", 0)
    print(f"   Clusters: {hot} hot-spots (HH+HHH), {cold} cold-spots (LL+LLL)")

    return {
        "indicadores": [
            {"id": "ivs", "rel": "IVS", "titulo": "Índice de Vulnerabilidad Social"},
            {"id": "ivs_pctl", "rel": "IVS_PCTL", "titulo": "Percentil de Vulnerabilidad (Nacional)"},
        ],
        "clusters": resumen,
    }


def registrar_en_manifest(resultados):
    """Agrega los indicadores analíticos al manifest (idempotente)."""
    manifest_path = DIR_DATOS / "manifest.json"
    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)

    for capa in manifest["capas"]:
        res = resultados.get(capa["id"])
        if not res:
            continue
        ids_existentes = {ind["id"] for ind in capa["indicadores"]}
        for ind in res["indicadores"]:
            if ind["id"] not in ids_existentes:
                capa["indicadores"].append(dict(ind))
        capa["clusters_ivs"] = res["clusters"]

    manifest["gi_categorias"] = GI_CATEGORIAS
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("manifest.json actualizado con indicadores analíticos.")


def actualizar_diccionario():
    """Agrega descripciones de los indicadores analíticos (idempotente)."""
    dic_path = DIR_DATOS / "diccionario_frontend.json"
    with open(dic_path, encoding="utf-8") as f:
        dic = json.load(f)

    nuevos = {
        "ivs": {
            "titulo": "Índice de Vulnerabilidad Social (IVS)",
            "descripcion": (
                "Índice compuesto (0 a 100) que resume la vulnerabilidad social de la unidad "
                "combinando NBI, privación material (IPMH), hacinamiento, vivienda precaria, "
                "falta de cobertura de salud, informalidad laboral y déficit de agua y cloaca. "
                "Cada componente se normaliza por su rango percentil y se promedia con pesos iguales. "
                "Valores más altos indican mayor vulnerabilidad relativa."
            ),
        },
        "ivs_pctl": {
            "titulo": "Percentil de Vulnerabilidad (Nacional)",
            "descripcion": (
                "Posición relativa de la unidad en la distribución nacional del IVS (0 a 100). "
                "Un valor de 90 indica que la unidad es más vulnerable que el 90% del país."
            ),
        },
    }
    dic.update(nuevos)
    with open(dic_path, "w", encoding="utf-8") as f:
        json.dump(dic, f, ensure_ascii=False, indent=2)
    print("diccionario_frontend.json actualizado.")


def main():
    print("========================================")
    print("CAPA ANALÍTICA DEL VISOR (IVS + CLUSTERS)")
    print("========================================")
    resultados = {}
    for nombre in CAPAS:
        res = procesar_capa(nombre)
        if res:
            resultados[nombre] = res
    if resultados:
        registrar_en_manifest(resultados)
        actualizar_diccionario()
    print("Análisis completo.")


if __name__ == "__main__":
    main()
