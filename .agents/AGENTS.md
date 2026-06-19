# Censo Nacional 2022 - Project Rules and Architecture

## Architecture Stack
- **NO Streamlit**: El proyecto ha sido completamente migrado y alejado de Streamlit debido a problemas de rendimiento crónicos con datasets geográficos masivos (errores `maxMessageSize`, lag, aspect ratio roto). **NO uses ni sugieras Streamlit para este proyecto.**
- **Backend (Preprocesamiento de Datos)**: Python puro con `geopandas` y `pyarrow`. El script maestro es `scripts/generar_visor.py`. Su función es leer los archivos Parquet originales, simplificar agresivamente las geometrías (tolerancia 0.01 para departamentos, 0.0005 para radios censales), purgar columnas innecesarias y exportarlos como `.json` ultraligeros a la carpeta `visor/datos/`. También orquesta un `manifest.json`.
- **Frontend (Visor SPA Estático)**: HTML puro, CSS y Vanilla JS utilizando **Maplibre GL JS 4.7+** y `simple-statistics`. Se encuentra en `visor/index.html`. Descarga los JSON a la memoria del navegador y delega todo el cálculo matemático (agrupamientos Jenks, Cuantiles) y la interpolación gráfica (Coropletas) a la tarjeta gráfica (GPU).
- **Servidor**: Un servidor HTTP minimalista en Python (`visor/servir.py`) invocado mediante `run_dashboard.bat`.

## Workflow de Desarrollo
1. Si agregas o alteras indicadores en los datos, debes modificar y ejecutar `python scripts/generar_visor.py` para regenerar los JSON estáticos.
2. Si modificas el frontend `visor/index.html`, no se requiere compilación. El usuario solo debe recargar la página (`http://localhost:8001`).
3. Para iniciar la app desde cero, el usuario ejecuta `run_dashboard.bat`.

## Mejores Prácticas Cartográficas (Reglas estrictas)
- **Modos Relativos por Defecto**: Al representar mapas de coropletas (polígonos de color), SIEMPRE fomenta el uso de tasas o porcentajes normalizados (ej. `% Hogares NBI`) por sobre valores absolutos. Los valores absolutos distorsionan visualmente el mapa haciéndolo parecer un mapa de densidad poblacional y deben reservarse solo para los tooltips o para simbología proporcional (burbujas).
