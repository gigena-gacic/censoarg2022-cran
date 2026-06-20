# Changelog y Notas de Sesión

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
