# Procesamiento Espacial del Censo Nacional 2022 (Argentina)

Este proyecto provee un pipeline automatizado para extraer, procesar y geolocalizar los microdatos del **Censo Nacional de Población, Hogares y Viviendas 2022 (INDEC)** a través de la base de datos Redatam, llevándolos a formatos espaciales modernos listos para análisis y visualización.

## 📌 Alcance
El procesamiento abarca **las 24 provincias argentinas** a nivel nacional completo (más de 45,6 millones de registros persona y ~16 millones de hogares).

El output se calcula a dos resoluciones geográficas:
1.  **Departamentos / Comunas** (514 polígonos, agrupando las 15 comunas de CABA en el identificador `02000` para compatibilidad con la grilla del IGN).
2.  **Radios Censales** (66.347 polígonos, nivel manzana/barrio con altísima granularidad).

## 📊 Variables Socioeconómicas Agregadas
Por cada polígono departamental y radio censal, el pipeline calcula totales absolutos y **porcentajes (0 a 100)**. Algunos de los ~40 indicadores:

-   `POB_TOT` / `POB_MAS` / `POB_FEM`: Población total, masculina y femenina.
-   `HOG_TOT` / `VIV_TOT`: Total de hogares y viviendas particulares.
-   `PROP_NBI`: Hogares con Necesidades Básicas Insatisfechas.
-   `PROP_IPMH_DEP`: Hogares con algún grado de privación material (IPMH categorías 2, 3 o 4).
-   `PROP_COBSAL` / `PROP_SIN_COBSAL`: Población con / sin cobertura de salud (obra social o prepaga).
-   `PROP_INTERNET` / `PROP_COMPU` / `PROP_CELULAR`: Equipamiento TIC de los hogares.
-   `PROP_AGUA_RED` / `PROP_CLOACA`: Acceso a agua de red y desagüe cloacal.
-   `PROP_PROPIETARIO` / `PROP_INQUILINOS`: Régimen de tenencia de la vivienda.
-   `TASA_EMPLEO` / `TASA_DESOCUP` / `TASA_INFORMALIDAD`: Indicadores del mercado laboral.
-   `TASA_ASISTENCIA` / `PROP_UNI_COMP`: Indicadores educativos.

> **Nota sobre la unidad:** los indicadores `PROP_*` y `TASA_*` se expresan como **porcentajes (0 a 100)**, no como proporciones 0–1. El catálogo completo se exporta en `03_geospatial/dim_indicadores.csv`.

## 🛠 Arquitectura del Pipeline

El stack está deliberadamente **alejado de Streamlit y de Pandas para microdatos** (ver `.agents/AGENTS.md`). Las etapas son:

### 1. Extracción de Microdatos (R)
`scripts/03_extract_microdata.R`
Utiliza los paquetes `redatamx` / `censo2022arg` para leer directamente la base nativa del INDEC (`cpv2022.rxdb`) y exportar bloques tabulares por provincia (`02_processed/provincias/<prov>/<prov>_PO_VP.parquet`), sorteando los límites de paginación de Redatam.

### 2. Agregación Analítica (DuckDB)
`scripts/04_build_duckdb.py`
Motor central del proyecto. Lee todos los parquets provinciales y, de forma vectorizada en SQL:
-   Construye las claves de enlace (`link_radio` de 9 dígitos y `link_depto` de 5 dígitos).
-   Deduplica a nivel hogar/vivienda (`clave_hogar`, `clave_vivienda`) antes de agregar.
-   Calcula todos los indicadores a ambos niveles geográficos.
-   Exporta en **formato largo / tidy** (`id_indicador`, `valor`) vía `UNPIVOT`.

DuckDB procesa el país completo en **< 1 minuto** (vs. > 4 horas con Pandas iterativo).

**Salidas en `03_geospatial/`:**
-   `hechos_censales_radios.parquet` — tabla de hechos por radio (`link_radio`, `id_indicador`, `valor`).
-   `hechos_censales_deptos.parquet` — ídem por departamento (`link_depto`, ...).
-   `dim_indicadores.csv` — diccionario de IDs de indicadores.

### 3. Capa Estática del Visor (GeoPandas)
`scripts/generar_visor.py`
Para testing local sin backend: pivotea la tabla de hechos a formato ancho, la une (`LEFT JOIN`, para no perder polígonos despoblados) con la cartografía base (shapefiles de `01_raw/cartography`), simplifica la topología y exporta GeoJSON ultraligeros + `manifest.json` a `visor/datos/`.

### 4. Backend en la nube (en transición)
`scripts/upload_to_supabase.py`
Sincroniza las tablas de hechos a **Supabase / PostgreSQL** (vía la extensión Postgres de DuckDB) leyendo `DATABASE_URL` desde `.env`. El roadmap apunta a servir *Vector Tiles* (MVT) dinámicos desde **FastAPI**.

### Validación
`scripts/validate_results.py` — verifica conteos de unidades, rango 0–100 de los indicadores relativos y totales base (`POB_TOT`, `HOG_TOT`, `VIV_TOT`) sobre las tablas de hechos.

### Capa analítica (Índice de Vulnerabilidad y clusters espaciales)
`scripts/05_analytics.py`
Post-procesa los GeoJSON del visor y agrega análisis de segundo orden, con metodología
consistente con el proyecto `urban-intel`:

> ⚠️ **Orden obligatorio:** `05_analytics.py` se monta *sobre* los GeoJSON que produce
> `generar_visor.py` (les inyecta `IVS`, `IVS_PCTL`, `GI_CAT`, `GI_Z`). Por lo tanto, **cada
> vez que se vuelva a correr `generar_visor.py` hay que correr `05_analytics.py` inmediatamente
> después**, o los datos quedan sin la capa analítica (el IVS y el toggle de clusters dejan de
> aparecer en el visor). El script es idempotente, así que repetirlo no duplica nada.

-   **IVS — Índice de Vulnerabilidad Social** (0-100): índice compuesto que combina NBI,
    privación material (IPMH), hacinamiento, vivienda precaria, falta de cobertura de salud,
    informalidad laboral y déficit de agua/cloaca. Cada componente se normaliza por **rango
    percentil** (robusto a sesgo/outliers y a unidades dispares) y se promedia ponderado.
-   **IVS_PCTL**: percentil nacional del IVS (posición relativa de la unidad).
-   **Getis-Ord Gi***: autocorrelación espacial del IVS (pesos por k=8 vecinos más cercanos,
    z-score analítico) que detecta **clusters** hot-spot / cold-spot significativos
    (taxonomía HH/HHH/LL/LLL/NS). Los resultados se inyectan en las propiedades del GeoJSON
    y los indicadores se registran en `manifest.json`.

## 🗺️ Herramienta de Visualización (SPA)
`visor/index.html` — visor geoespacial de políticas públicas basado en **MapLibre GL JS 4.7+**, `simple-statistics`, Turf.js y Chart.js, sin backend. Características:
- **Buscador de Jurisdicción** con cálculo de bounding box dinámico (`FlyTo` + enmascaramiento del resto del país).
- **Índice de Vulnerabilidad Social (IVS)** y su percentil nacional como indicadores seleccionables.
- **Clusters de vulnerabilidad (Getis-Ord Gi*)**: capa que colorea hot-spots / cold-spots con su leyenda y resumen en el dashboard.
- **Ficha de posición relativa (clic)**: al clickear una unidad muestra su percentil respecto de las unidades visibles + su IVS y categoría de cluster.
- **Modo Bivariado** (matriz 3×3 de terciles, scatter plot y correlación de Pearson con test t de significancia).
- **Hotspots por Burbujas Proporcionales** (centroides vía Turf).
- **Clasificación** Jenks / Cuantiles / Continuo y mitigación de asimetría (Log1p).
- **Dashboard Ejecutivo** con histograma, top/bottom 5 y metadatos del indicador.

## ⚙️ Setup y Ejecución

### Prerrequisitos (datos no incluidos en el repo)
- `bases_censo2022_RedatamX.zip` y `metadatos_censo2022_redatam.zip` del INDEC, en la raíz del proyecto.
- Los `.zip` de shapefiles (INDEC/IGN) en la carpeta apuntada por `SHAPES_DIR` (ver `.env.example`).
- Python 3.11+ y R 4.5+.

### Pasos
```bash
# 1. Configurar variables de entorno
cp .env.example .env   # y completar DATABASE_URL / SHAPES_DIR

# 2. Instalar dependencias Python
pip install -r requirements.txt

# 3. Preparar el workspace (descomprime bases, metadatos y shapefiles)
python scripts/01_setup_workspace.py

# 4. Instalar dependencias R y extraer microdatos
Rscript scripts/02_install_r_dependencies.R
Rscript scripts/03_extract_microdata.R

# 4b. (una sola vez, opcional) congelar las versiones R que funcionan -> renv.lock
#     Correr DESPUÉS de verificar que la extracción anda. Luego: renv::restore()
Rscript scripts/02b_snapshot_renv.R

# 5. Agregar con DuckDB -> tablas de hechos en 03_geospatial/
python scripts/04_build_duckdb.py

# 6. Generar los JSON del visor local
python scripts/generar_visor.py

# 6b. Capa analítica: Índice de Vulnerabilidad Social + clusters Getis-Ord
#     SIEMPRE después de generar_visor.py (regenerar el paso 6 borra esta capa).
python scripts/05_analytics.py

# 7. (opcional) Validar y/o subir a Supabase
python scripts/validate_results.py
python scripts/upload_to_supabase.py
```

En Windows, `run_dashboard.bat` automatiza la creación del venv, la instalación de dependencias, `generar_visor.py` y el lanzamiento del visor en `http://localhost:8001`.

## 🧪 Validación y Consistencia
Los totales nacionales fueron validados contra los cuadros oficiales del INDEC. No hay pérdida de población a escala de radios censales (45.618.784 habitantes) y los indicadores relativos validan dentro del rango porcentual 0–100.

## 🌱 Roots Seed
Este repositorio fue inicializado con la arquitectura de memoria dinámica [roots_seed](https://github.com/ctmil/roots_seed), que garantiza la trazabilidad contextual e iterativa del desarrollo. La memoria del proyecto (changelog, tareas, auditorías) vive en `.roots/`.
