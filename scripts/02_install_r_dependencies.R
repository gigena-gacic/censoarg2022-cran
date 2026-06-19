# scripts/02_install_r_dependencies.R

# Configure SSL revocation bypass for R downloads
Sys.setenv(CURL_SSL_NO_REVOKE = "1")
options(repos = c(
  rodriduran = "https://rodriduran.r-universe.dev",
  ideasybits = "https://ideasybits.r-universe.dev",
  CRAN = "https://cloud.r-project.org"
))
options(download.file.method = "curl")
options(download.file.extra = "--ssl-no-revoke")

install_if_missing <- function(package_name) {
  if (!requireNamespace(package_name, quietly = TRUE)) {
    message(paste("\n--- Installing package:", package_name, "---"))
    # We specify type = "win.binary" to force the installation of pre-compiled binaries
    install.packages(package_name, type = "win.binary")
  } else {
    message(paste("Package already installed:", package_name))
  }
}

# Install core CRAN packages
install_if_missing("remotes")
install_if_missing("arrow")
install_if_missing("sf")

# Install redatamx and censo2022arg as binaries from R-Universe/CRAN
install_if_missing("redatamx")
install_if_missing("censo2022arg")

# Verification
message("\nVerifying installations:")
verification <- sapply(c("remotes", "arrow", "sf", "redatamx", "censo2022arg"), requireNamespace, quietly = TRUE)
print(verification)
