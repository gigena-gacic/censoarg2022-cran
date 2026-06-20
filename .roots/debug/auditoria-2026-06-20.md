# Auditoría integral del proyecto — 2026-06-20

> Auditoría de solo lectura sobre tres ejes: (1) corrección de datos del pipeline,
> (2) frontend y datos del visor, (3) higiene del repo y reproducibilidad.
> Severidad: **CRÍTICO** / **MEDIO** / **MENOR**. Cada hallazgo cita `archivo:línea`.

## Veredicto general

El núcleo del proyecto está **sólido**: los mapeos de variables crudas REDATAM → indicadores
en [scripts/04_build_duckdb.py](../../scripts/04_build_duckdb.py) son **correctos y verificables
contra el diccionario** (la versión productiva ya corrigió los errores que sobrevivían en
`check_sums.py`). No hay secretos expuestos ni blobs grandes trackeados; el `.gitignore` está bien.

Los problemas reales son de **dos clases**: (a) *drift de documentación/datos auxiliares*
(README desactualizado, `validate_results.py` roto, IDs `ipmh` desalineados) y
(b) *reproducibilidad* (rutas absolutas hardcodeadas, sin archivo de dependencias).

---

## 1. Corrección de datos (pipeline DuckDB)

### CRÍTICO
- **C1 — Unidad de proporciones: 0-100 vs 0.0-1.0.** El SQL multiplica por `100.0` en TODAS las
  proporciones ([04_build_duckdb.py:73-105](../../scripts/04_build_duckdb.py#L73)) → produce
  **porcentajes 0-100**. El README afirma "proporciones (0.0 a 1.0)"
  ([README.md:13](../../README.md#L13), [README.md:57](../../README.md#L57)). El visor y
  `diccionario_frontend.json` asumen porcentajes, así que el SQL es coherente con el frontend;
  **el README es el desactualizado**.
- **C2 — `validate_results.py` está roto.** Marca `OutOfBounds` todo `PROP_* > 1`
  ([validate_results.py:35](../../scripts/validate_results.py#L35)); con salida 0-100 reportaría
  casi todas las filas como inválidas. Además referencia el inexistente `04_spatial_aggregation.py`.
  Fix: umbral `> 100`.

### MEDIO (decisiones de definición a documentar)
- **M1 — `POB_ASAL` excluye servicio doméstico** ([:127-128](../../scripts/04_build_duckdb.py#L127)).
  `po_p30_34 IN ('2')` solo cuenta "empleada/obrera". El servicio doméstico (P30=1) es asalariado y
  el más informal → `TASA_INFORMALIDAD` posiblemente subestimada. Decidir y documentar si entra (`IN ('1','2')`).
- **M2 — `VIV_PRECARIAS` no incluye "pieza en inquilinato" (V01=5)** ([:155](../../scripts/04_build_duckdb.py#L155))
  pese a que la descripción del visor dice incluirla. Inconsistencia doc↔SQL.
- **M3 — "Propietario" = solo "Propia" (H22=1)** ([:146](../../scripts/04_build_duckdb.py#L146)),
  pero README y diccionario dicen "vivienda **y terreno**" (eso requiere cruzar con H23).
- **M4 — Hacinamiento captura "2 o más pers/cuarto"** (`h20_hacina_6 IN ('5','6')`,
  [:148](../../scripts/04_build_duckdb.py#L148)), no "más de 2" como dice la descripción. Reformular texto.

### MENOR
- **m1 — Columnas muertas en `hogares_base`:** `h13_10`, `h20_5` se materializan pero no se usan
  ([:38-39](../../scripts/04_build_duckdb.py#L38)).
- **m2 — `IN ('1', 1)`** mezcla string/int; defensivo e inofensivo, solo redundante.

### Mapeos VERIFICADOS correctos
p02_0 (sexo), p19_4 (cobertura), edad_1 (rangos), po_p22_27 (indígena), po_p25_30 (afro),
po_p13_18 (migrante), po_p06_7 (asiste), po_p10_11+po_p11_12 (uni completa), po_condact_32 (empleo),
po_p30_34+po_descapor_35 (informalidad), nbi_tot_7, ipmh_4, h24a/b/c (TIC), h14_11 (agua),
h18_3 (cloaca), h22_7 (tenencia), inmat_9 (materialidad). Todos coinciden con el diccionario.

### Nota sobre scripts exploratorios
`check_sums.py` es la versión **anterior/buggy** (usaba `po_p12_13`, `po_p35_36`, `h13_10`, `h20_5`).
No reusar como referencia — `04_build_duckdb.py` ya tiene los mapeos corregidos. Los `search_*.py`
documentan cómo el usuario halló las variables correctas.

---

## 2. Frontend y datos del visor

### CRÍTICO
- **C2-fe — `prop_ipmh_sev` no existe; el dato real es `prop_ipmh_dep`.** Desalineación:
  - [metadata_indicadores.json:31](../../visor/datos/metadata_indicadores.json#L31) define `prop_ipmh_sev` (inválido) y **falta** `prop_ipmh_dep`.
  - [insights_estrategicos.json:8](../../visor/datos/insights_estrategicos.json#L8) cita `PROP_IPMH_SEV` (inválido).
  - `dim_indicadores.csv`, `manifest.json` y `diccionario_frontend.json` usan `PROP_IPMH_DEP` (correcto).
  Fix: renombrar en los dos archivos rotos. Ojo semántico: "Severo" ≠ "algún grado de privación (2/3/4)".
- **C1-fe — Las `TASA_*` se formatean como absolutos en mapa/leyenda/tooltip.**
  `colorPct`/`muestra` usan `isRel = colId.startsWith("PROP_")` ([index.html:490](../../visor/index.html#L490),
  [:836](../../visor/index.html#L836)) sin incluir `TASA_`. El pipeline trata `TASA_` como relativo
  ([generar_visor.py:26](../../scripts/generar_visor.py#L26)) y `updateDashboard`
  ([index.html:601](../../visor/index.html#L601)) **sí** incluye `TASA_` → comportamiento contradictorio.
  Una tasa de 7.3% se muestra como "7". Fix: helper único `startsWith("PROP_")||startsWith("TASA_")`.
- **C3-fe — Performance:** `radios.json` (154 MB) se carga entero con `fetch().json()`
  ([index.html:298](../../visor/index.html#L298)) y se calculan 66k centroides con Turf en el hilo
  principal ([:336-345](../../visor/index.html#L336)); cada `pintar()` re-mapea/ordena 66k features.
  Fix futuro: vector tiles / PMTiles + centroides precalculados en el pipeline. (Liga con el roadmap MVT.)

### MEDIO
- **M1-fe — `Math.max(...vals)` con spread sobre ~66k** ([index.html:803](../../visor/index.html#L803))
  puede lanzar `RangeError`; usar `reduce`. Además `maxVal` global → burbujas diminutas al filtrar un dpto.
- **M2-fe — Modo "Continuo" calcula mal p5/p95:** indexa `vals` **sin ordenar** en vez de `sortedVals`
  ([index.html:499-501](../../visor/index.html#L499)).
- **M3-fe — Log1p sin guarda para negativos** ([index.html:403](../../visor/index.html#L403)) → NaN
  silencioso en cortes/interpolate; el umbral de sesgo (1.2) solo mitiga cola derecha.
- **M4-fe — `isSignificant` da `true` con `n<=2` o `|r|=1`** ([index.html:390](../../visor/index.html#L390));
  usa z=1.96 en vez de t de Student. Con zoom extremo reporta correlaciones perfectas como reales.
- **M5-fe — `procesarDistribucion` muta el DOM** (`container-log` show/hide) dentro del cálculo de color;
  queda visible e inerte al pasar a bivariado.

### MENOR
- `metadata_indicadores.json` **no se carga** en `index.html` (el front usa `diccionario_frontend.json`,
  [:258](../../visor/index.html#L258)) → posiblemente metadata huérfana. Confirmar quién la consume.
- `prop_hacinados`: el diccionario_frontend dice ">2/cuarto", metadata dice ">3 crítico" → definiciones contradictorias.
- Texto del panel "quintiles en GPU (p5-p95)" ([:118](../../visor/index.html#L118)) es heredado/engañoso.
- Chart.js: `destroy()` sin `=null` en salidas tempranas; accesibilidad (sin `aria-label`/`label for`).
- `generar_visor.py`: `pivot` sin respaldo ante duplicados; `set()` en `columnas_mantener`
  ([:112](../../scripts/generar_visor.py#L112)) reordena no-determinísticamente; **no** genera
  diccionario/metadata/insights (mantenidos a mano → explica el drift de C2-fe).
- Verificar que `link_depto` conserve el cero a la izquierda (`astype(str)` de int rompería el match
  del buscador, que filtra por `id_dpto` = `link_radio[:5]`).

---

## 3. Higiene del repo y reproducibilidad

### CRÍTICO
- **C1-repo — Rutas absolutas `c:\Users\jmeco\...` en 24 lugares.** Rompe portabilidad total.
  Pipeline: [01_setup_workspace.py:6-7](../../scripts/01_setup_workspace.py#L6) (incl. `SHAPES_DIR`
  externo), [03_extract_microdata.R:13](../../scripts/03_extract_microdata.R#L13),
  [04_build_duckdb.py:6](../../scripts/04_build_duckdb.py#L6),
  [upload_to_supabase.py:14](../../scripts/upload_to_supabase.py#L14),
  [validate_results.py:53](../../scripts/validate_results.py#L53). Fix: derivar de `Path(__file__)` o env var.
- **C2-repo — Sin archivo de dependencias.** No hay `requirements.txt`/`environment.yml`/`renv.lock`.
  Deps Python reales: `duckdb`, `pandas`, `geopandas`, `pyarrow`, `python-dotenv`. R: declaradas en
  `02_install_r_dependencies.R` pero sin versiones fijas.

### MEDIO
- **M1-repo — README describe arquitectura anterior** (pandas, `04_spatial_aggregation.py`,
  outputs `censo_*.gpkg`). La real es DuckDB + formato largo (`hechos_censales_*.parquet`) + `generar_visor.py`.
- **M2-repo — 13 scripts exploratorios sin trackear** (`check_*`, `search_*`, `dump_dict.py`, etc.).
  Decidir: borrar o mover a `scripts/exploratory/` + gitignore. Riesgo de `git add .` accidental.
- **M3-repo — Restos de Streamlit** pese a "NO Streamlit" en AGENTS.md: existe `.streamlit/config.toml`
  (ignorado pero presente en disco). `run_dashboard.bat` no instala `duckdb`/`python-dotenv` y su nombre
  es engañoso (lanza un HTTP estático, no un dashboard). Considerar renombrar a `run_visor.bat`.

### MENOR / CORRECTO
- **Tracking de grandes archivos: CORRECTO.** `bases...zip` (1.27 GB), `test.html` (257 MB),
  `radios.json` (162 MB) — todos ignorados, ninguno trackeado.
- **Secretos: CORRECTO.** `upload_to_supabase.py` usa `os.environ.get` + `load_dotenv`; el único
  string tipo credencial es un placeholder de ejemplo. No hay `.env` en el repo.
- Falta `.env.example` (documentar `DATABASE_URL`, `SHAPES_DIR`).
- Scripts post-04 (`generar_visor`, `upload_to_supabase`, `validate_results`) sin prefijo numérico.
- El flujo **no es ejecutable por un tercero**: rutas absolutas + `SHAPES_DIR` externo no documentado +
  ZIP base de 1.27 GB sin origen documentado + sin `requirements.txt`. Falta sección "Setup/Run" en README.

---

## Acciones prioritarias (orden sugerido)

1. **(trivial, datos rotos)** Renombrar `prop_ipmh_sev`→`prop_ipmh_dep` en `metadata_indicadores.json`
   e `insights_estrategicos.json` (C2-fe).
2. **(trivial, visible)** Incluir `TASA_` en la detección de relativos del visor (C1-fe).
3. **(trivial)** Arreglar `validate_results.py` a rango 0-100 (C2) y actualizar README (C1, M1-repo).
4. **(bug real)** Modo "Continuo": usar `sortedVals` para p5/p95 (M2-fe).
5. **(reproducibilidad)** `requirements.txt` + `renv.lock`; rutas relativas/env vars (C1/C2-repo).
6. **(definiciones)** Decidir y documentar asalariado (M1), vivienda precaria (M2), propietario (M3), hacinamiento (M4).
7. **(higiene)** Resolver scripts exploratorios y borrar `.streamlit/` (M2/M3-repo).
8. **(performance, mayor esfuerzo)** Migrar `radios.json` a vector tiles / PMTiles (C3-fe; liga con roadmap MVT).
