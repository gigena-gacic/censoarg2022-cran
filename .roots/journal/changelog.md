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
- Implementar **Modo Bivariable** con Matriz de Colores 3x3 y Scatter Plot en el Dashboard.
