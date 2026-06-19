# Procesamiento Espacial del Censo Nacional 2022 (Argentina)

Este proyecto provee un pipeline automatizado para extraer, procesar y geolocalizar los microdatos del **Censo Nacional de Población, Hogares y Viviendas 2022 (INDEC)** a través de la base de datos Redatam, llevándolos a formatos espaciales modernos (GeoParquet y GeoPackage) listos para análisis y visualización.

## 📌 Alcance
El procesamiento abarca **las 24 provincias argentinas** a nivel nacional completo (más de 45.6 millones de registros persona y ~16 millones de hogares).

El output del proyecto se divide en dos resoluciones geográficas:
1.  **Departamentos / Comunas** (514 polígonos, agrupando las 15 comunas de CABA en el identificador `02000` para compatibilidad con la grilla del IGN).
2.  **Radios Censales** (66.347 polígonos, nivel manzana/barrio con altísima granularidad).

## 📊 Variables Socioeconómicas Agregadas
Por cada polígono departamental y radio censal, el pipeline calcula totales absolutos y proporciones relativas (0.0 a 1.0) para los siguientes indicadores:

-   `POB_TOT` / `POB_MAS` / `POB_FEM`: Población total, masculina y femenina.
-   `HOG_TOT` / `VIV_TOT`: Total de hogares y viviendas habitadas.
-   `PROP_NBI`: Hogares con Necesidades Básicas Insatisfechas.
-   `PROP_IPMH_DEP`: Hogares con privación material (Índice de Privación Material de los Hogares).
-   `PROP_COBSAL`: Población con cobertura de salud (Obra social o prepaga).
-   `PROP_INTERNET`: Hogares con conexión a Internet.
-   `PROP_COMPU`: Hogares que poseen computadora o tablet.
-   `PROP_AGUA_RED`: Hogares provistos de agua por cañería de red pública.
-   `PROP_CLOACA`: Hogares con inodoro con descarga a red pública (cloaca).
-   `PROP_PROPIETARIO`: Hogares que son dueños de la vivienda y del terreno.

## 🛠 Arquitectura del Pipeline

El procesamiento consta de dos etapas principales:

### 1. Extracción de Microdatos (R)
`scripts/03_extract_microdata.R`
Utiliza el paquete `redatamx` para leer directamente la base nativa del INDEC (`cpv2022.rxdb`) y exportar bloques en formato tabular sin procesar. Este script sortea los límites de paginación de Redatam uniendo los datos en archivos masivos por provincia (`_PO_VP.parquet`).

### 2. Agregación Espacial (Python)
`scripts/04_spatial_aggregation.py`
Lee los parquets provinciales generados en el paso anterior.
-   Construye las claves de enlace (`link_radio` de 9 dígitos y `link_depto` de 5 dígitos).
-   Agrega y calcula todos los indicadores listados arriba a ambos niveles geográficos usando operaciones vectorizadas de `pandas`.
-   Cruza (join) los datos tabulares con la cartografía base (Shapefiles del INDEC y del IGN).
-   Exporta los archivos finales a `03_geospatial/`.
-   **Opcional**: El script `scripts/generar_visor.py` toma los archivos GeoParquet, simplifica agresivamente las topologías y los exporta a GeoJSON ultraligeros en `visor/datos/` para su consumo inmediato sin servidor.

## 🗺️ Herramienta de Visualización (SPA)
El proyecto incluye un visor geospacial de políticas públicas altamente optimizado (`visor/index.html`) basado en Maplibre GL JS, sin dependencias de backend. Sus características principales incluyen:
- **Buscador de Jurisdicción (Autocomplete)**: Cálculo de Bounding Box dinámico (`turf.js`) con `FlyTo` y enmascaramiento visual del resto del país.
- **Identificador de Hotspots (Filtro Bivariable)**: Permite resaltar polígonos interceptando una variable primaria clasificada (coropleta) con un umbral lógico (ej. `>` o `<`) sobre una variable secundaria.
- **Ficha Resumen Exportable**: Al hacer clic en una unidad geográfica, se genera una tabla en memoria con sus estadísticas absolutas y relativas, lista para ser exportada a PDF o impresa (resolución de página nativa).

## 📂 Salidas (Outputs)
Los archivos resultantes se encuentran en el directorio `03_geospatial/`:

-   `censo_departamentos.gpkg` / `censo_departamentos.parquet`
-   `censo_radios.gpkg` / `censo_radios.parquet`
-   Tablas en crudo sin geometría: `censo_tabulado_departamentos.csv` y `censo_tabulado_radios.csv`

## 🧪 Validación y Consistencia
Los totales nacionales cruzados geográficamente fueron validados contra los cuadros oficiales del INDEC. No hay pérdida de población en la escala de Radios Censales (45,618,784 habitantes), y las métricas socioeconómicas validan estadísticamente entre valores proporcionales `0.0` y `1.0`.

## 🌱 Roots Seed
Este repositorio fue inicializado utilizando la arquitectura estándar de memoria dinámica [roots_seed](https://github.com/ctmil/roots_seed), lo que garantiza la trazabilidad contextual e iterativa del desarrollo de estos pipelines.
