# scripts/03_extract_microdata.R

# In Windows, we inject the R installation folder into the PATH environment variable
# to ensure Rscript subprocesses spawned by callr can find the R engine.
if (.Platform$OS.type == "windows") {
  Sys.setenv(PATH = paste("C:\\Program Files\\R\\R-4.5.2\\bin", Sys.getenv("PATH"), sep = ";"))
}
Sys.setenv(CURL_SSL_NO_REVOKE = "1")

library(censo2022arg)

# 1. Setup workspace directories relative to the current project.
# Derive the workspace from this script's location so it is portable.
get_script_dir <- function() {
  args <- commandArgs(trailingOnly = FALSE)
  file_arg <- grep("^--file=", args, value = TRUE)
  if (length(file_arg) > 0) {
    return(normalizePath(dirname(sub("^--file=", "", file_arg))))
  }
  normalizePath(getwd())
}
workspace_dir <- normalizePath(file.path(get_script_dir(), ".."))
raw_redatam_dir <- file.path(workspace_dir, "01_raw", "redatam")
processed_dir <- file.path(workspace_dir, "02_processed")

# Configure censo2022arg data folder
message("Configuring censo2022arg data directory...")
censo_configurar(raw_redatam_dir)

# 2. Check engine status
message("\nVerifying REDATAM extraction engine status...")
engine_ok <- censo_verificar_engine()
if (!engine_ok) {
  stop("REDATAM engine is not ready. Please run the patch script 'scripts/patch_redengine.py' first.")
}

# 3. Define paths to databases manually (since they are unzipped into specific folders)
dic_vp <- file.path(raw_redatam_dir, "Base_VP", "cpv2022.rxdb")
dic_po <- file.path(raw_redatam_dir, "Base_PO_A_IG", "cpv2022.rxdb")
dic_vc <- file.path(raw_redatam_dir, "Base_VC_PSC", "cpv2022col.rxdb")

# 4. Extract microdata
# To extract all provinces, set provincias = "all".
# For testing or fast prototype, you can pass a specific province code, e.g. 94 for Tierra del Fuego.
# Province codes:
#   02: Ciudad Autónoma de Buenos Aires
#   06: Buenos Aires
#   ...
#   94: Tierra del Fuego, Antártida e Islas del Atlántico Sur
provincias_a_procesar <- "all"  # Default to Tierra del Fuego for safety, change to "all" for full country.

message(sprintf("\nStarting REDATAM extraction for province(s): %s", paste(provincias_a_procesar, collapse = ", ")))
extraction_result <- extraer_redatam(
  provincias = provincias_a_procesar,
  dic_path_vp = dic_vp,
  dic_path_po = dic_po,
  dic_path_vc = dic_vc,
  output_dir = processed_dir,
  control_dir = NULL # Set to raw_redatam_dir/metadatos/Control de universos if you want to verify against INDEC publications
)

message("\nExtraction completed successfully!")
print(extraction_result)
