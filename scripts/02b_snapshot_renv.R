# scripts/02b_snapshot_renv.R
#
# Genera (o actualiza) renv.lock capturando las versiones EXACTAS de los
# paquetes R actualmente instalados y funcionando en este proyecto.
#
# Cuándo correrlo: una sola vez, DESPUÉS de que 02_install_r_dependencies.R y
# 03_extract_microdata.R hayan funcionado correctamente. La idea es "congelar"
# el entorno que de verdad anda (incluido el redatamx parcheado).
#
# Uso:   Rscript scripts/02b_snapshot_renv.R
#
# Para reconstruir el entorno en otra máquina, luego basta con:
#   renv::restore()
#
# ⚠️ AVISO sobre el motor REDATAM parcheado:
# renv registra el ORIGEN de cada paquete (r-universe / CRAN). Un futuro
# `renv::restore()` reinstalará redatamx desde ese origen, es decir SIN los
# parches manuales (patch_redengine.py / downgrade_redatamx.py). Tras un
# restore en limpio, volvé a aplicar esos parches y verificá el motor con
# censo_verificar_engine() antes de extraer.

# Repos desde donde se resuelven los paquetes (deben coincidir con 02_install_*).
options(repos = c(
  rodriduran = "https://rodriduran.r-universe.dev",
  ideasybits = "https://ideasybits.r-universe.dev",
  CRAN       = "https://cloud.r-project.org"
))
Sys.setenv(CURL_SSL_NO_REVOKE = "1")
options(download.file.method = "curl")
options(download.file.extra = "--ssl-no-revoke")

# 1. Asegurar que renv esté instalado.
if (!requireNamespace("renv", quietly = TRUE)) {
  message("Instalando renv...")
  install.packages("renv")
}

# Trabajar desde la raíz del proyecto (este script vive en scripts/).
get_script_dir <- function() {
  args <- commandArgs(trailingOnly = FALSE)
  file_arg <- grep("^--file=", args, value = TRUE)
  if (length(file_arg) > 0) {
    return(normalizePath(dirname(sub("^--file=", "", file_arg))))
  }
  normalizePath(getwd())
}
project_dir <- normalizePath(file.path(get_script_dir(), ".."))
setwd(project_dir)
message(sprintf("Proyecto: %s", project_dir))

# Paquetes clave del pipeline (renv además autodetecta los `library()` de scripts/).
pkgs <- c("remotes", "arrow", "sf", "redatamx", "censo2022arg", "renv")

# 2. Inicializar renv si el proyecto aún no lo tiene, sin reinstalar nada
#    (usamos la librería de paquetes ya instalada).
if (!file.exists("renv.lock") && !dir.exists("renv")) {
  message("Inicializando renv (bare, sin reinstalar)...")
  renv::init(bare = TRUE, restart = FALSE)
}

# 3. Capturar las versiones instaladas en el lockfile.
#    type = "all" guarda todo lo instalado; si preferís solo lo declarado,
#    cambialo a "explicit" o pasá `packages = pkgs`.
message("Generando renv.lock con las versiones instaladas...")
renv::snapshot(packages = pkgs, type = "all", prompt = FALSE)

message("\nListo. renv.lock generado/actualizado en la raíz del proyecto.")
message("Reconstruir en otra máquina:  renv::restore()")
