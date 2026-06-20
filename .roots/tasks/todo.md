# Pendientes (TODO)

- [x] Evolucionar el visor a Herramienta de Gestión de Políticas Públicas (Buscador, Hotspots, Ficha Resumen).
- [ ] Revisar y depurar la lista de indicadores (Variables Base) para que sean altamente relevantes y comparables entre departamentos y regiones, armando perfiles municipales estandarizados.
- [ ] Automatizar la subida de los archivos GeoParquet resultantes (en `03_geospatial/`) a una base de datos geoespacial en la nube (ej. PostGIS, bucket de AWS o Google Cloud Storage).

## Hallazgos de auditoría 2026-06-20 (ver `debug/auditoria-2026-06-20.md`)

### Fixes rápidos (datos rotos / bugs visibles) — RESUELTOS 2026-06-20
- [x] Renombrar `prop_ipmh_sev` → `prop_ipmh_dep` en `metadata_indicadores.json` e `insights_estrategicos.json` (C2-fe).
- [x] Visor: helper `esRelativo()` (`PROP_`+`TASA_`) aplicado en `colorPct`, `muestra`, `updateDashboard` (C1-fe).
- [x] Modo "Continuo": p5/p95 sobre `sortedVals` (M2-fe).
- [x] `Math.max(...vals)` → `reduce` (M1-fe).
- [x] `isSignificant`: t de Student con `tCrit95(df)`, `n<4`/`|r|>=1` → no significativo (M4-fe).
- [x] Log1p: guarda contra valores negativos (M3-fe); `container-log` se oculta en bivariado (M5-fe).

### Documentación / validación — RESUELTOS 2026-06-20
- [x] `validate_results.py` reescrito: valida tablas de hechos largas, rango 0-100, totales base (C2). Probado: POB_TOT=45.618.787.
- [x] README reescrito: backend DuckDB, outputs `hechos_censales_*`, formato largo, sección Setup/Run (C1, M1-repo).

### Reproducibilidad — RESUELTOS 2026-06-20 (salvo renv.lock)
- [x] `requirements.txt` creado (duckdb, geopandas, pandas, pyarrow, python-dotenv); `run_dashboard.bat` usa `-r requirements.txt`.
- [~] `renv.lock` para R: script `scripts/02b_snapshot_renv.R` creado; falta correrlo en una sesión R
      real (`Rscript scripts/02b_snapshot_renv.R`) para materializar el lockfile con el redatamx parcheado.
- [x] Rutas absolutas → `Path(__file__)` / env vars en 04, upload_to_supabase, 01_setup, validate, 03 (R) (C1-repo).
- [x] `.env.example` creado; `.env` agregado a `.gitignore`.
- [x] 13 scripts exploratorios + `dictionary_dump.csv` movidos a `scripts/exploratory/` (gitignored).
- [x] `.streamlit/` eliminado.

### Definiciones — RESUELTAS 2026-06-20 (decisión del usuario)
- [x] Asalariado: `POB_ASAL` ahora es total (incluye servicio doméstico, P30 1+2); se agregó `POB_ASAL_SIN_SD` (solo P30=2). Informalidad sobre el total (M1).
- [x] Vivienda precaria: se incluyó "pieza en inquilinato" (V01=5) en `VIV_PRECARIAS` (M2). Pipeline re-corrido.
- [x] Propietario: descripción corregida a "vivienda propia (H22)" (M3).
- [x] Hacinamiento: descripción corregida a "2 o más pers/cuarto" (M4).

### Performance (mayor esfuerzo, liga con roadmap MVT) — PENDIENTE
- [ ] Migrar `radios.json` (156 MB) a vector tiles / PMTiles; precalcular centroides en el pipeline (C3-fe).
