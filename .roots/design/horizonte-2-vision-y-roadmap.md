# Visión de producto y roadmap — "Inteligencia Territorial" (Horizonte 2+)

> Documento de diseño/estrategia. Captura la tesis del producto, las tres lentes analíticas
> nuevas, el análisis comercial (a quién y cómo se vende) y el plan de integración con
> `urban-intel` vía H3. Redactado el 2026-06-20 a partir de una sesión de discusión estratégica.
> Es la "estrella polar" del proyecto: las tareas concretas viven en [tasks/todo.md](../tasks/todo.md).

## 1. La tesis: de "pintar un dato sobre el mapa" a "entender el territorio"

Todos los visores de censo de Argentina (REDATAM web del INDEC, "Argentina en Mapas",
dashboards provinciales) son **variable-first y atados a la geografía**: elegís un indicador →
pintás una coropleta → leés "esta zona es roja". Nuestro visor ya hace eso mejor que el promedio
(IVS, clusters Gi*, bivariado, percentil al clic).

El **salto superador** es invertir el paradigma: pasar a un sistema **place-first y
structure-aware**, que entiende *qué tipo de lugar* es cada radio, *a qué otros lugares se parece*,
y *dónde están las costuras sociales*. Eso no existe hoy para el censo argentino.

Todo lo de abajo es calculable **100% offline** con el stack actual (numpy/scipy/scikit-learn +
geopandas), montado como un paso `06_*.py` sobre lo que ya produce `05_analytics.py`. Sin backend
pesado (la migración a backend/MVT es una decisión ortogonal de infraestructura, no de producto).

## 2. Las tres lentes analíticas nuevas

### Lente 1 — Tipologías Territoriales (la base) 🧬
**Qué es:** clustering no supervisado (k-means/GMM) sobre los ~12 indicadores relativos ya
normalizados por rango percentil, que parte los 66k radios (o los 514 deptos) en **6-9 "tipos de
territorio"** con huella propia. Después se **caracteriza cada cluster post-hoc** analizando el
perfil de indicadores de sus miembros (qué variables lo definen respecto de la media nacional). El
nombre del arquetipo ("periferia con déficit habitacional", "rural disperso envejecido", "núcleo
urbano consolidado", "asentamiento informal", …) es interpretación nuestra sobre ese fingerprint,
no sale del algoritmo.

**Por qué importa:** el mapa deja de mostrar "% NBI" y muestra **a qué mundo pertenece cada
lugar**. Es, en la práctica, una **segmentación geodemográfica** — el equivalente argentino de
Mosaic (Experian) o Acorn (CACI), productos vendidos hace décadas en el mundo. Argentina no tiene
uno bueno y abierto: esta es la cuña comercial más rápida de mostrar.

**Cómo (técnico):** `06_tipologias.py` → estandarizar features (reutilizar el percentil de `05`),
k elegido por silhouette / coeficiente de Calinski-Harabasz, columna `TIPO` + leyenda + perfil por
tipo (radar) en el manifest. Frontend: toggle de tipología + radar por tipo. Es la base técnica de
las otras dos lentes (comparten el espacio de features normalizado).

### Lente 2 — Gemelos Estructurales (similitud) 👯
**Qué es:** clic en cualquier radio/depto → resalta los lugares más parecidos del país, sin
importar dónde estén (k-NN en el espacio de indicadores normalizados, distancia coseno/euclídea, no
en el espacio geográfico). Rompe la tiranía del mapa: un radio de Salta puede ser "gemelo
socioeconómico" de uno del conurbano.

**Reencuadre honesto (decisión metodológica):** la promesa NO es causal. Con un corte transversal
de un solo censo **no se puede** responder "¿qué política funcionó en lugares como este?" — falta la
variable de resultado, falta el tiempo (panel) y hay **variables omitidas** por todos lados. Lo que
la similitud honestamente entrega es **estructural/descriptivo**: focalización (mismo paquete de
diagnóstico), **benchmarking de pares** (comparar contra la cohorte real, no contra el promedio
nacional que distorsiona) y **detección del gemelo que rompe el patrón** (dos lugares iguales con un
indicador raro → ahí hay algo para investigar). Reencuadrar siempre como "gemelos estructurales",
sin promesa causal.

**El moat está en enriquecer el espacio de features.** Censo solo = MVP descriptivo, replicable por
cualquiera. Censo **+ geovoto-ar + estimación de PBG vía NTL/MODIS + accesibilidad de urban-intel**
= un espacio que nadie más tiene armado para Argentina, y que de paso **mitiga el sesgo de variables
omitidas** que la propia similitud sufre.

**Cómo (técnico):** cálculo client-side al clic sobre las features cargadas (66k × ~12 dims es
liviano en JS). Cero precálculo, cero almacenamiento. Resalta el top-N y rankea por distancia.

### Lente 3 — Fronteras Sociales (las costuras) ⚡
**Qué es:** detección de **bordes**, no de niveles. Para cada par de radios *vecinos* (que comparten
límite) se calcula el salto de vulnerabilidad |ΔIVS| (o distancia vectorial) y se dibujan como
**líneas encendidas** las fronteras con mayor discontinuidad. Es el mapa de la desigualdad *abrupta*:
"acá, cruzando la calle, el mundo cambia".

**No es un Moran (distinción metodológica clave):**
- **Getis-Ord Gi\*** (ya en `05_analytics.py`) y **Local Moran (LISA)** viven en el **nodo**:
  responden "¿este lugar se parece a sus vecinos?" → hot/cold-**spots** y outliers espaciales.
- **Fronteras / *areal wombling*** (Womble 1951; Jacquez & Greiling) vive en la **arista** del grafo
  de adyacencia: mide la **discontinuidad** entre dos unidades que comparten borde.
- Complementarias: un cold-spot grande y homogéneo en Gi\* **no tiene fronteras internas**, pero su
  **borde con el hot-spot de al lado** es exactamente la frontera que ilumina la L3. Gi\* pinta las
  regiones; el wombling dibuja las costuras entre regiones. (El cuadrante HL/LH de LISA es lo más
  cercano, pero sigue siendo propiedad del *punto*, no del *par*.)

**Por qué importa:** es la más impactante visualmente y la que **nadie hizo** con el censo argentino.
Para real estate, las fronteras de vulnerabilidad ≈ bordes de valor / frente de gentrificación.

**Cómo (técnico):** `06_fronteras.py` con adyacencia geopandas (`touches`) → para cada arista el
salto → GeoJSON de segmentos-frontera con intensidad. Opcional barato: reportar de paso los outliers
LISA (HL/LH). Frontend: capa de líneas sobre los límites.

## 3. Módulo Trayectoria (Censo 2010) — fase futura

**¿Vale la pena?** Sí, **acotado**, por una razón técnica dura:
- **Los radios NO son estables 2010↔2022** (se redibujan cada censo). Comparar "el mismo" radio es
  inválido sin **interpolación areal**, que mete error y es laburo serio.
- **Los departamentos sí son casi estables** → comparación directa y limpia.
- **La armonización de variables** es el otro costo (el cuestionario cambió: IPMH no existía igual,
  TIC cambió, etc.). Queda un subconjunto curado (~30-50%) comparable.

**Veredicto:** vale la pena **a nivel departamento, con indicadores curados**, porque da lo único que
un snapshot no tiene: **trayectoria** ("dónde subió y dónde bajó la vulnerabilidad en 12 años"). Es,
de lejos, la narrativa más vendible para el público político. Radio-level: fase 2 con interpolación
areal (ver ponderación WorldPop abajo). No es "comparar dos censos", es "construir el módulo
trayectoria sobre deptos".

## 4. Análisis comercial (a quién, cómo, con qué)

### Policy makers (gobernadores / intendentes) — mercado difícil, no anclar acá al inicio
Ciclos largos, presupuesto político, compra por relación. Usos con apetito real:
- **Focalización del gasto social / priorización de obra**: el cruce IVS × accesibilidad
  (urban-intel) responde "dónde está la necesidad Y la gente no llega al servicio". Radio-level,
  táctico, para intendentes.
- **Cruce con geovoto** (vulnerabilidad × comportamiento electoral) → potente para **consultoras de
  campaña** (tienen plata, ciclos cortos, deciden rápido). Es éticamente gris; decisión consciente.

**Cómo venderles:** nunca "un visor de censo" (commodity, el INDEC lo regala). Vender **la decisión**
(diagnóstico territorial para el plan de gobierno, mapa de focalización) y probablemente como
**servicio (consultoría + herramienta)**, no licencias SaaS a una provincia.

### Empresarios — *el mejor mercado para arrancar* (pagan, ciclo corto, ROI claro)
La **L1 (tipologías) es una segmentación geodemográfica lista para usar**. Verticales:

| Vertical | Qué compran | Qué lente/dato pega |
|---|---|---|
| Real estate / desarrolladores | gradiente de valor, gentrificación | **L3 fronteras** + trayectoria |
| Retail / expansión | site selection, poder de compra, densidad | L1 + **PBG-NTL** (el censo es flojo en ingreso) |
| Banca / seguros / fintech | riesgo geográfico, red de sucursales, market sizing | L1 + L2 (cohortes de pares) |
| Consumo masivo / FMCG | trade marketing, distribución por territorio | L1 (segmentación lista) |
| Telcos / utilities | planificación de infra | censo + urban-intel (accesibilidad) |

Perfil del comprador: equipos de **expansión, inteligencia de mercado, riesgo, trade-marketing**.
No al IT.

### Beachhead recomendado
Arrancar **comercial/privado** (real estate + retail + consultoría de campaña), que paga y valida
rápido, y con esa caja financiar la jugada de sector público. Posicionar como **capa de inteligencia
territorial / segmentación**, no como mapa.

## 5. Integración con `urban-intel` vía H3 (el pegamento)

> Mapa técnico completo de urban-intel en el informe de exploración (sesión 2026-06-20). Acá el plan.

**Son ortogonales y multiplicativos, no compiten:**
- **Censo = sustrato socio-demográfico** (*quién* vive dónde, vulnerabilidad, estructura). El
  **denominador / la demanda**.
- **urban-intel = motor físico-funcional** (H3, OSM, ruteo Dijkstra, accesibilidad a servicios,
  actividad económica por NTL). La **oferta / cómo funciona la ciudad**.

> **Producto policy killer:** Población vulnerable (censo) × baja accesibilidad a salud/educación
> (urban-intel) = **zona de intervención prioritaria** (matriz 2×2 necesidad × acceso).
> **Producto comercial:** segmento de poder de compra (censo+NTL) × accesibilidad y competencia
> (urban-intel) = **site selection**.

### Datos clave de urban-intel (para la integración)
- **H3 resolución 8 fija** (~500m de arista; `config.py` → `H3_RESOLUTION = 8`; la API re-grilla 7-10).
- Población de **Kontur** (ya nativa en H3-8): `data/{city}/hex_population.parquet` `[h3_id, population]`.
- `engine/spatial.py` → **Getis-Ord Gi\* con pesos por k-ring** (k_rings=1 por default) + p-valores
  Monte Carlo. **Taxonomía idéntica a la nuestra** (HHH/HH/H/NS/L/LL/LLL, +NP/NS).
- `engine/accessibility.py` → índices `gravity_access` (decay exp), `priority_index`, `prioridad`
  (= √pop × t^1.5), Gini/Lorenz. Normaliza con **min-max**, no percentil-rank.
- Salidas GeoJSON + Parquet; backend FastAPI; frontend Deck.gl + MapLibre.

### Plan de integración
1. **H3 res 8 como moneda común.** Interpolar los radios censales → grilla H3-8 produciendo
   `hex_censo.parquet [h3_id, <indicadores censales>]`.
2. **Interpolación dasimétrica ponderada por WorldPop** (decisión del usuario — ver §6). Para cada
   celda H3 y radio que la intersecta, el peso es la población WorldPop dentro de la intersección
   (H3 ∩ radio). **Repartir los conteos ABSOLUTOS** del censo (POB_TOT, HOG_NBI, …) proporcional a
   ese peso, y **recomputar las tasas en H3** a partir de los numeradores/denominadores ya
   reasignados (NO promediar tasas — sería incorrecto). Ya tenemos los absolutos en las tablas de
   hechos, así que esto es directo.
3. **Join sobre `h3_id`** con `hex_population.parquet` y las salidas de accesibilidad de urban-intel.
   Ambos mundos viven en la misma grilla.
4. **Reutilizar `engine/spatial.py` de urban-intel** (Gi* por k-ring) para el IVS sobre H3, en vez
   del cKDTree de `05_analytics.py` → **converge la metodología espacial** entre los dos proyectos.
5. **Componer índices cross-domain:** IVS (social) × índice de accesibilidad (físico) → matriz de
   prioridad. urban-intel **aporta las variables omitidas** (accesibilidad, NTL) que arreglan el
   sesgo de la L2.
6. **Armonizar normalización:** empujar **percentil-rank como normalización compartida** (la nuestra,
   robusta a sesgo) o documentar explícitamente la divergencia con el min-max de urban-intel.

**Producto unificado:** no es "censo" ni "urban-intel", es una **plataforma de inteligencia
territorial Argentina** = *quién* (censo) × *cómo funciona* (urban-intel) × *cómo vota* (geovoto) ×
*cómo produce* (NTL/PBG). Modular: el censo es el módulo "sustrato social"; urban-intel el módulo
"físico/accesibilidad". Forest model: dos Trees del mismo Grove, `relation: integrates`.

## 6. Decisión técnica registrada — interpolación radios→H3 con WorldPop

El usuario definió usar la **capa raster de WorldPop** (~100m) como superficie de ponderación para
la interpolación dasimétrica radio→H3, en lugar de areal weighting simple (proporción de área) o de
la población Kontur (que ya está agregada a H3-8, la misma resolución del target y por lo tanto no
sub-asigna bien dentro de la celda). WorldPop, al ser más fino que H3-8, da una superficie de
ponderación independiente y correcta. Herramientas: rasterio/rioxarray + zonal stats con coberturas
parciales exactas (p. ej. `exactextract`/`rasterstats`) sobre los polígonos de intersección H3∩radio.

## 7. Orden de construcción recomendado

1. **L1 — Tipologías** (`06_tipologias.py` + UI): base técnica y producto comercial más rápido.
2. **L2 — Gemelos estructurales** (frontend, sobre el espacio de features de L1).
3. **L3 — Fronteras** (`06_fronteras.py` + capa de líneas).
4. **Integración H3 + WorldPop** (interpolación + join con urban-intel).
5. **Módulo Trayectoria 2010** (deptos, indicadores curados).

## 8. Riesgos / realidades a no olvidar

- Sector público: ciclos largos, política, presupuesto. No anclar el negocio ahí al inicio.
- Ética de datos: el cruce vulnerabilidad × electoral (geovoto) es gris; decisión consciente.
- El censo es **flojo en ingreso** → el poder de compra real necesita PBG-NTL.
- Radios no estables entre censos → trayectoria solo limpia a nivel depto sin interpolación areal.
- Armonización de variables 2010↔2022 es laburo real (subconjunto curado).
