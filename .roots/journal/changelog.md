# Changelog y Notas de Sesión

## [2026-06-20] - Resolución de hallazgos de auditoría (críticos + medios)

Se aplicaron los fixes de la auditoría. Detalle de estado en [tasks/todo.md](../tasks/todo.md).

**Datos / pipeline:**
- `prop_ipmh_sev` → `prop_ipmh_dep` en metadata e insights (lookup roto resuelto).
- `validate_results.py` reescrito para validar las tablas de hechos en formato largo (rango 0-100,
  totales base). Verificado: POB_TOT=45.618.787, todos los indicadores relativos en 0-100.
- **Nuevo indicador `POB_ASAL_SIN_SD`**: `POB_ASAL` pasó a ser el total (incluye servicio doméstico,
  P30 1+2) y se agregó la variante sin servicio doméstico (P30=2). Informalidad sobre el total. (decisión usuario)
- `VIV_PRECARIAS` ahora incluye "pieza en inquilinato/hotel/pensión" (V01=5). (decisión usuario)
- Pipeline re-corrido (`04_build_duckdb.py` + `generar_visor.py`); JSON del visor regenerados.

**Frontend (visor):**
- Helper `esRelativo()` (`PROP_`+`TASA_`) unifica el formateo — las tasas ya no se muestran como absolutos.
- Modo "Continuo" calcula p5/p95 correctamente; `Math.max` con spread reemplazado por `reduce`.
- Significancia estadística con t de Student (`tCrit95`), no z fija; `n<4`/`|r|>=1` → no significativo.
- Log1p con guarda para negativos; `container-log` se oculta en bivariado.

**Repo / reproducibilidad:**
- README reescrito (arquitectura DuckDB real + sección Setup/Run).
- `requirements.txt` y `.env.example` creados; `.env` y `scripts/exploratory/` agregados a `.gitignore`.
- Rutas absolutas `c:\Users\jmeco\...` reemplazadas por rutas derivadas de `__file__` / env vars.
- 13 scripts exploratorios movidos a `scripts/exploratory/`; `.streamlit/` eliminado.
- JSON autorales del visor (diccionario/metadata/insights) ahora versionados (excepción en `.gitignore`).

**Pendientes:** `renv.lock` real para R; migración de `radios.json` (156 MB) a vector tiles (liga con roadmap MVT).

## [2026-06-20] - Auditoría integral del proyecto

Se realizó una auditoría de solo lectura en tres ejes (corrección de datos del pipeline,
frontend/datos del visor, higiene del repo y reproducibilidad). Informe completo en
[debug/auditoria-2026-06-20.md](../debug/auditoria-2026-06-20.md) y acciones cargadas en
[tasks/todo.md](../tasks/todo.md).

**Veredicto:** el núcleo es sólido — los mapeos de variables REDATAM en `04_build_duckdb.py`
son correctos y verificables contra el diccionario; no hay secretos ni blobs grandes trackeados.
Los problemas son de drift documental/datos auxiliares y de reproducibilidad.

**Hallazgos destacados:**
- CRÍTICO: `prop_ipmh_sev` (metadata/insights) no existe; el dato real es `prop_ipmh_dep`.
- CRÍTICO: el visor formatea las `TASA_*` como absolutos (solo detecta `PROP_`).
- CRÍTICO: rutas absolutas hardcodeadas en 24 lugares + ausencia de `requirements.txt`/`renv.lock`.
- CRÍTICO: README describe la arquitectura anterior (pandas) y `validate_results.py` valida 0-1 cuando el SQL produce 0-100.
- MEDIO: definiciones a documentar (asalariado/servicio doméstico, vivienda precaria, propietario, hacinamiento).
- Performance: `radios.json` (154 MB) cargado entero + 66k centroides en el hilo principal (liga con roadmap MVT).

## [2026-06-19] - Refactorización UI/UX y Corrección de Datos DuckDB

### Añadido / Modificado
- **Motor Analítico (DuckDB)**: 
  - Se corrigió el mapeo de variables crudas desde los parquets de REDATAM en `scripts/04_build_duckdb.py`.
  - La variable de Edad se actualizó de `po_p03_3` (categórica) a `edad_1` (continua).
  - La Cobertura de Salud se actualizó a `p19_4`, asignando valores correctos para con obra social (1, 2) y sin obra social (3).
  - Auto-reconocimiento indígena corregido a `po_p22_27`.
- **UI/UX Cartográfica**:
  - Se eliminó el "Modo Absoluto" de la simbología coroplética (polígonos) para forzar buenas prácticas cartográficas (las coropletas siempre son tasas o porcentajes relativos).
  - Se implementó un motor de **Hotspots por Burbujas Proporcionales** (`capa-bubble`). Al cruzar un indicador relativo (%) con uno absoluto (burbuja), el tamaño del radio crece dinámicamente con el volumen poblacional.
  - Se agregó una corrección de visibilidad para evitar los "puntos fantasmas" de MapLibre (círculos de radio 0 con contorno dibujado).
  - Se previno el error 404 del `favicon.ico` inyectando un tag meta vacío en `index.html`.
  - Se resolvió un bug crítico de inicialización (`updateModos is not defined`) que causaba una caída en cascada de las dependencias de capas en MapLibre.

### Pendiente / Next Steps
- Explorar detección automática de sesgos en la distribución de variables y aplicación de transformaciones logarítmicas.

## [2026-06-20] - Implementación Bivariada Cartográfica y Dashboard

### Añadido / Modificado
- **Modo Bivariable**:
  - Se habilitó la capacidad de cruzar dos indicadores sociodemográficos en la misma vista ("Eje X" y "Eje Y").
  - El motor de color `pintar()` bifurca ahora hacia `colorBivariado()` cuando el modo está activo, mapeando los colores contra una matriz de cuantiles (terciles) de 3x3.
  - La leyenda de colores se modificó para ser un componente de matriz interactiva 2D (Cyans y Magentas).
- **Dashboard y Tooltips**:
  - Al estar en Modo Bivariado, el histograma se reemplaza por un `Scatter Plot` (`Chart.js`) interactivo.
  - Se agregó el cálculo en tiempo real de la Correlación de Pearson y su magnitud de fuerza (Fuerte, Moderada, Débil).
  - Los Tooltips informan dinámicamente sobre qué Cuadrante Matemático cae la Unidad Geográfica actual.
- **Hotspots de Burbujas Fix**:
  - MapLibre GL dibujaba un círculo de burbuja proporcional *por cada vértice* del polígono. Se arregló introduciendo un proceso con Turf.js para calcular el centroide dinámicamente y asignar las burbujas a una fuente `GeoJSON` de tipo Point.
- **Topología Geográfica (Fix)**:
  - Se cambió la estrategia de preprocesamiento espacial en `generar_visor.py` de `INNER JOIN` a `LEFT JOIN`. Esto previene la eliminación de polígonos que no tienen registros censales (ej. áreas despobladas, industriales), evitando "huecos" visuales en el visor, mostrándolos correctamente como "sin dato".

### Pendiente / Next Steps (TO-DO & Nuevas Ideas)
- [ ] **Investigación de Datos Faltantes**: Usar agentes investigadores para parsear los diccionarios y el REDATAM source para encontrar por qué faltan algunos identificadores que arrojan "0" o null.
- [ ] **Backend Dinámico (API)**: Empezar a planificar la transición de la carga local de JSON estáticos hacia la API de Supabase / FastAPI con *Vector Tiles* (MVT) para mejorar la escalabilidad y los tiempos de carga en navegadores de bajo rendimiento.
- [ ] **Buscador Inverso**: Implementar funcionalidad para que, al clickear un polígono en el mapa, el dashboard no solo muestre la información cruda, sino que resalte qué tan arriba o abajo está respecto a la jurisdicción (percentil relativo).
- [ ] **Exportación de Insights**: Agregar funcionalidad para exportar la vista actual (mapa + panel) a PDF o PNG para que el analista gubernamental pueda adjuntarlo directamente a informes de política pública.
