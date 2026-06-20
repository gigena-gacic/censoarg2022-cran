# Censo Nacional 2022 - Project Rules and Architecture

## Architecture Stack
- **NO Streamlit**: El proyecto ha sido completamente migrado y alejado de Streamlit debido a problemas de rendimiento crónicos con datasets geográficos masivos (errores `maxMessageSize`, lag, aspect ratio roto). **NO uses ni sugieras Streamlit para este proyecto.**
- **Backend Analítico (Preprocesamiento)**: DuckDB. Todas las agregaciones a nivel de radio censal de las docenas de archivos parquet se realizan de manera vectorizada y normalizada con DuckDB en el script `scripts/04_build_duckdb.py`. Produce datos en formato largo/tidy (`hechos_censales_radios.parquet`). El uso de Pandas para grandes *merges* y *groupbys* iterativos sobre geometrías masivas demostró ser ineficiente (más de 4 horas de procesamiento continuo contra < 1 minuto en DuckDB). No uses Pandas para procesar microdatos.
- **Backend API (En transicion)**: El objetivo a futuro es proveer los datos a través de una API en Render utilizando **FastAPI** y **Supabase** (PostGIS) entregando *Vector Tiles* (MVT) dinámicamente. Actualmente existe el script `scripts/upload_to_supabase.py` para sincronizar con la DB.
- **Capa Estática (Local)**: Para testing local sin API, el script `scripts/generar_visor.py` pivotea la tabla de hechos de DuckDB de nuevo a formato ancho para unirla con los polígonos usando Geopandas, exportando JSON ultraligeros a `visor/datos/`.
- **Frontend (Visor SPA Estático)**: HTML puro, CSS y Vanilla JS utilizando **Maplibre GL JS 4.7+** y `simple-statistics`. Se encuentra en `visor/index.html`. Delega todo el cálculo matemático (agrupamientos Jenks, Cuantiles) y la interpolación gráfica (Coropletas) a la GPU.
- **Servidor Local**: Un servidor HTTP minimalista en Python (`visor/servir.py`) invocado mediante `run_dashboard.bat`.

## Workflow de Desarrollo
1. Si agregas nuevas variables censales o indicadores, debes alterar el query en `scripts/04_build_duckdb.py` para que lo agrupe y luego ejecutarlo.
2. Tras procesar en DuckDB, corre `python scripts/generar_visor.py` para regenerar los JSON estáticos del visor local, lo que consolidará los datos para UI local. (A futuro, la app web consumirá directamente el API).
3. Si modificas el frontend `visor/index.html`, no se requiere compilación. El usuario solo debe recargar la página local (`http://localhost:8001`).

## Mejores Prácticas Cartográficas (Reglas estrictas)
- **Modos Relativos por Defecto**: Al representar mapas de coropletas (polígonos de color), SIEMPRE fomenta el uso de tasas o porcentajes normalizados (ej. `% Hogares NBI`) por sobre valores absolutos. Los valores absolutos distorsionan visualmente el mapa haciéndolo parecer un mapa de densidad poblacional y deben reservarse solo para los tooltips o para simbología proporcional (burbujas).
