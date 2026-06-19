library(censo2022arg)
library(redatamx)

Sys.setenv(PATH = paste("C:\\Program Files\\R\\R-4.5.2\\bin", Sys.getenv("PATH"), sep = ";"))

db_path <- "C:/Users/jmeco/Dev/censoarg2022-cran/01_raw/redatam/Base_PO_A_IG/cpv2022.rxdb"
db <- redatam_open(db_path)

sink("C:/Users/jmeco/Dev/censoarg2022-cran/02_processed/variables_redatam.txt")
print("=== ENTIDADES ===")
print(redatam_entities(db))

print("=== VARIABLES PERSONA ===")
print(redatam_variables(db, "PERSONA"))

print("=== VARIABLES HOGAR ===")
print(redatam_variables(db, "HOGAR"))

print("=== VARIABLES VIVIENDA ===")
print(redatam_variables(db, "VIVIENDA"))
sink()
