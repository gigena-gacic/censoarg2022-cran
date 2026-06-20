import duckdb
import os
import time
from pathlib import Path

def main():
    workspace = str(Path(__file__).resolve().parent.parent)
    parquet_glob = os.path.join(workspace, "02_processed", "provincias", "*", "*_PO_VP.parquet").replace('\\', '/')
    output_dir = os.path.join(workspace, "03_geospatial").replace('\\', '/')
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    print("Initializing DuckDB...")
    start_time = time.time()
    
    con = duckdb.connect(database=':memory:')
    
    print("Creating views...")
    con.execute(f"""
    CREATE VIEW censo_base AS 
    SELECT *,
        idprov_2 || idpto_6 || idfrac_7 || idradio_8 AS link_radio,
        CASE WHEN idprov_2='02' THEN '02000' ELSE idprov_2 || idpto_6 END AS link_depto
    FROM read_parquet('{parquet_glob}');
    """)
    
    con.execute("""
    CREATE VIEW hogares_base AS
    SELECT 
        clave_hogar, 
        ANY_VALUE(link_radio) as link_radio, 
        ANY_VALUE(link_depto) as link_depto,
        ANY_VALUE(CAST(nbi_tot_7 AS VARCHAR)) as nbi_tot_7,
        ANY_VALUE(CAST(ipmh_4 AS VARCHAR)) as ipmh_4,
        ANY_VALUE(CAST(h24a_9 AS VARCHAR)) as h24a_9,
        ANY_VALUE(CAST(h24b_10 AS VARCHAR)) as h24b_10,
        ANY_VALUE(CAST(h24c_11 AS VARCHAR)) as h24c_11,
        ANY_VALUE(CAST(h13_10 AS VARCHAR)) as h13_10,
        ANY_VALUE(CAST(h14_11 AS VARCHAR)) as h14_11,
        ANY_VALUE(CAST(h18_3 AS VARCHAR)) as h18_3,
        ANY_VALUE(CAST(h22_7 AS VARCHAR)) as h22_7,
        ANY_VALUE(CAST(h20_5 AS VARCHAR)) as h20_5,
        ANY_VALUE(CAST(h20_hacina_6 AS VARCHAR)) as h20_hacina_6
    FROM censo_base
    GROUP BY clave_hogar;
    """)

    con.execute("""
    CREATE VIEW viviendas_base AS
    SELECT
        clave_vivienda,
        ANY_VALUE(link_radio) as link_radio,
        ANY_VALUE(link_depto) as link_depto,
        ANY_VALUE(CAST(v01_6 AS VARCHAR)) as v01_6,
        ANY_VALUE(CAST(inmat_9 AS VARCHAR)) as inmat_9
    FROM censo_base
    GROUP BY clave_vivienda;
    """)

    def generate_agg_sql(level):
        return f"""
        SELECT 
            t_p.{level},
            -- Personas absolutos
            t_p.POB_TOT, t_p.POB_MAS, t_p.POB_FEM, t_p.POB_COBSAL,
            t_p.POB_SIN_COBSAL, t_p.POB_0_14, t_p.POB_15_64, t_p.POB_65_MAS,
            t_p.POB_INDIGENA, t_p.POB_AFRO, t_p.POB_MIGRANTE_EXT,
            t_p.POB_4_17, t_p.POB_ASISTE_ESC, t_p.POB_25_MAS, t_p.POB_UNI_COMPLETA,
            t_p.POB_14_MAS, t_p.POB_OCUPADA, t_p.POB_DESOCUPADA, t_p.POB_ASAL, t_p.POB_ASAL_SIN_SD, t_p.POB_ASAL_INF,
            t_p.POB_PEA,
            
            -- Personas proporciones
            COALESCE(t_p.POB_COBSAL * 100.0 / NULLIF(t_p.POB_TOT, 0), 0) AS PROP_COBSAL,
            COALESCE(t_p.POB_FEM * 100.0 / NULLIF(t_p.POB_TOT, 0), 0) AS PROP_FEM,
            COALESCE(t_p.POB_65_MAS * 100.0 / NULLIF(t_p.POB_TOT, 0), 0) AS PROP_65_MAS,
            COALESCE(t_p.POB_SIN_COBSAL * 100.0 / NULLIF(t_p.POB_TOT, 0), 0) AS PROP_SIN_COBSAL,
            COALESCE(t_p.POB_INDIGENA * 100.0 / NULLIF(t_p.POB_TOT, 0), 0) AS PROP_INDIGENA,
            COALESCE(t_p.POB_AFRO * 100.0 / NULLIF(t_p.POB_TOT, 0), 0) AS PROP_AFRO,
            COALESCE(t_p.POB_MIGRANTE_EXT * 100.0 / NULLIF(t_p.POB_TOT, 0), 0) AS PROP_MIGRANTE,
            COALESCE(t_p.POB_ASISTE_ESC * 100.0 / NULLIF(t_p.POB_4_17, 0), 0) AS TASA_ASISTENCIA,
            COALESCE(t_p.POB_UNI_COMPLETA * 100.0 / NULLIF(t_p.POB_25_MAS, 0), 0) AS PROP_UNI_COMP,
            COALESCE(t_p.POB_OCUPADA * 100.0 / NULLIF(t_p.POB_14_MAS, 0), 0) AS TASA_EMPLEO,
            COALESCE(t_p.POB_DESOCUPADA * 100.0 / NULLIF(t_p.POB_PEA, 0), 0) AS TASA_DESOCUP,
            COALESCE(t_p.POB_ASAL_INF * 100.0 / NULLIF(t_p.POB_ASAL, 0), 0) AS TASA_INFORMALIDAD,
            
            -- Hogares absolutos
            t_h.HOG_TOT, t_h.HOG_NBI, t_h.HOG_IPMH1, t_h.HOG_IPMH2, t_h.HOG_IPMH3, t_h.HOG_IPMH4,
            t_h.HOG_INTERNET, t_h.HOG_CELULAR, t_h.HOG_COMPU, t_h.HOG_AGUA_RED, t_h.HOG_CLOACA,
            t_h.HOG_PROPIETARIO, t_h.HOG_INQUILINO, t_h.HOG_HACINAMIENTO,
            
            -- Hogares proporciones
            COALESCE(t_h.HOG_NBI * 100.0 / NULLIF(t_h.HOG_TOT, 0), 0) AS PROP_NBI,
            COALESCE((t_h.HOG_IPMH2 + t_h.HOG_IPMH3 + t_h.HOG_IPMH4) * 100.0 / NULLIF(t_h.HOG_TOT, 0), 0) AS PROP_IPMH_DEP,
            COALESCE(t_h.HOG_INTERNET * 100.0 / NULLIF(t_h.HOG_TOT, 0), 0) AS PROP_INTERNET,
            COALESCE(t_h.HOG_CELULAR * 100.0 / NULLIF(t_h.HOG_TOT, 0), 0) AS PROP_CELULAR,
            COALESCE(t_h.HOG_COMPU * 100.0 / NULLIF(t_h.HOG_TOT, 0), 0) AS PROP_COMPU,
            COALESCE(t_h.HOG_AGUA_RED * 100.0 / NULLIF(t_h.HOG_TOT, 0), 0) AS PROP_AGUA_RED,
            COALESCE(t_h.HOG_CLOACA * 100.0 / NULLIF(t_h.HOG_TOT, 0), 0) AS PROP_CLOACA,
            COALESCE(t_h.HOG_PROPIETARIO * 100.0 / NULLIF(t_h.HOG_TOT, 0), 0) AS PROP_PROPIETARIO,
            COALESCE(t_h.HOG_INQUILINO * 100.0 / NULLIF(t_h.HOG_TOT, 0), 0) AS PROP_INQUILINOS,
            COALESCE(t_h.HOG_HACINAMIENTO * 100.0 / NULLIF(t_h.HOG_TOT, 0), 0) AS PROP_HACINADOS,
            
            -- Viviendas
            t_v.VIV_TOT, t_v.VIV_PRECARIAS,
            COALESCE(t_v.VIV_PRECARIAS * 100.0 / NULLIF(t_v.VIV_TOT, 0), 0) AS PROP_VIV_PREC
            
        FROM (
            SELECT {level},
                COUNT(*) AS POB_TOT,
                SUM(CASE WHEN p02_0 IN ('2', 2) THEN 1 ELSE 0 END) AS POB_MAS,
                SUM(CASE WHEN p02_0 IN ('1', 1) THEN 1 ELSE 0 END) AS POB_FEM,
                SUM(CASE WHEN p19_4 IN ('1', '2', 1, 2) THEN 1 ELSE 0 END) AS POB_COBSAL,
                SUM(CASE WHEN p19_4 IN ('3', 3) THEN 1 ELSE 0 END) AS POB_SIN_COBSAL,
                SUM(CASE WHEN TRY_CAST(edad_1 AS INTEGER) <= 14 THEN 1 ELSE 0 END) AS POB_0_14,
                SUM(CASE WHEN TRY_CAST(edad_1 AS INTEGER) BETWEEN 15 AND 64 THEN 1 ELSE 0 END) AS POB_15_64,
                SUM(CASE WHEN TRY_CAST(edad_1 AS INTEGER) >= 65 THEN 1 ELSE 0 END) AS POB_65_MAS,
                SUM(CASE WHEN po_p22_27 IN ('1', 1) THEN 1 ELSE 0 END) AS POB_INDIGENA,
                SUM(CASE WHEN po_p25_30 IN ('1', 1) THEN 1 ELSE 0 END) AS POB_AFRO,
                SUM(CASE WHEN po_p13_18 IN ('3', 3) THEN 1 ELSE 0 END) AS POB_MIGRANTE_EXT,
                SUM(CASE WHEN TRY_CAST(edad_1 AS INTEGER) BETWEEN 4 AND 17 THEN 1 ELSE 0 END) AS POB_4_17,
                SUM(CASE WHEN po_p06_7 IN ('1', 1) AND TRY_CAST(edad_1 AS INTEGER) BETWEEN 4 AND 17 THEN 1 ELSE 0 END) AS POB_ASISTE_ESC,
                SUM(CASE WHEN TRY_CAST(edad_1 AS INTEGER) >= 25 THEN 1 ELSE 0 END) AS POB_25_MAS,
                SUM(CASE WHEN po_p10_11 IN ('7', '8', 7, 8) AND po_p11_12 IN ('1', 1) AND TRY_CAST(edad_1 AS INTEGER) >= 25 THEN 1 ELSE 0 END) AS POB_UNI_COMPLETA,
                SUM(CASE WHEN po_condact_32 IS NOT NULL THEN 1 ELSE 0 END) AS POB_14_MAS,
                SUM(CASE WHEN po_condact_32 IN ('1', 1) THEN 1 ELSE 0 END) AS POB_OCUPADA,
                SUM(CASE WHEN po_condact_32 IN ('2', 2) THEN 1 ELSE 0 END) AS POB_DESOCUPADA,
                SUM(CASE WHEN po_p30_34 IN ('1', '2', 1, 2) THEN 1 ELSE 0 END) AS POB_ASAL,
                SUM(CASE WHEN po_p30_34 IN ('2', 2) THEN 1 ELSE 0 END) AS POB_ASAL_SIN_SD,
                SUM(CASE WHEN po_p30_34 IN ('1', '2', 1, 2) AND po_descapor_35 IN ('3', 3) THEN 1 ELSE 0 END) AS POB_ASAL_INF,
                SUM(CASE WHEN po_condact_32 IN ('1', '2', 1, 2) THEN 1 ELSE 0 END) AS POB_PEA
            FROM censo_base
            GROUP BY {level}
        ) t_p
        LEFT JOIN (
            SELECT {level},
                COUNT(*) AS HOG_TOT,
                SUM(CASE WHEN nbi_tot_7 IN ('1', 1) THEN 1 ELSE 0 END) AS HOG_NBI,
                SUM(CASE WHEN ipmh_4 IN ('1', 1) THEN 1 ELSE 0 END) AS HOG_IPMH1,
                SUM(CASE WHEN ipmh_4 IN ('2', 2) THEN 1 ELSE 0 END) AS HOG_IPMH2,
                SUM(CASE WHEN ipmh_4 IN ('3', 3) THEN 1 ELSE 0 END) AS HOG_IPMH3,
                SUM(CASE WHEN ipmh_4 IN ('4', 4) THEN 1 ELSE 0 END) AS HOG_IPMH4,
                SUM(CASE WHEN h24a_9 IN ('1', 1) THEN 1 ELSE 0 END) AS HOG_INTERNET,
                SUM(CASE WHEN h24b_10 IN ('1', 1) THEN 1 ELSE 0 END) AS HOG_CELULAR,
                SUM(CASE WHEN h24c_11 IN ('1', 1) THEN 1 ELSE 0 END) AS HOG_COMPU,
                SUM(CASE WHEN h14_11 IN ('1', 1) THEN 1 ELSE 0 END) AS HOG_AGUA_RED,
                SUM(CASE WHEN h18_3 IN ('1', 1) THEN 1 ELSE 0 END) AS HOG_CLOACA,
                SUM(CASE WHEN h22_7 IN ('1', 1) THEN 1 ELSE 0 END) AS HOG_PROPIETARIO,
                SUM(CASE WHEN h22_7 IN ('2', 2) THEN 1 ELSE 0 END) AS HOG_INQUILINO,
                SUM(CASE WHEN h20_hacina_6 IN ('5', '6', 5, 6) THEN 1 ELSE 0 END) AS HOG_HACINAMIENTO
            FROM hogares_base
            GROUP BY {level}
        ) t_h ON t_p.{level} = t_h.{level}
        LEFT JOIN (
            SELECT {level},
            COUNT(*) AS VIV_TOT,
            SUM(CASE WHEN v01_6 IN ('2', '3', '5', '6', '7', 2, 3, 5, 6, 7) OR inmat_9 IN ('4', 4) THEN 1 ELSE 0 END) AS VIV_PRECARIAS
        FROM viviendas_base
            GROUP BY {level}
        ) t_v ON t_p.{level} = t_v.{level}
        """

    print("Executing aggregation for Radios...")
    con.execute(f"CREATE OR REPLACE TABLE agg_radios AS {generate_agg_sql('link_radio')};")
    
    print("Executing aggregation for Departamentos...")
    con.execute(f"CREATE OR REPLACE TABLE agg_deptos AS {generate_agg_sql('link_depto')};")

    print(f"Aggregations complete. Time elapsed: {time.time() - start_time:.2f} seconds.")

    print("Unpivoting and writing to parquet (Normalized Long Format)...")
    
    unpivot_radio = """
    COPY (
        UNPIVOT agg_radios 
        ON COLUMNS(* EXCLUDE (link_radio))
        INTO
            NAME id_indicador
            VALUE valor
    ) TO '{}/hechos_censales_radios.parquet' (FORMAT PARQUET);
    """.format(output_dir)

    unpivot_depto = """
    COPY (
        UNPIVOT agg_deptos 
        ON COLUMNS(* EXCLUDE (link_depto))
        INTO
            NAME id_indicador
            VALUE valor
    ) TO '{}/hechos_censales_deptos.parquet' (FORMAT PARQUET);
    """.format(output_dir)

    con.execute(unpivot_radio)
    con.execute(unpivot_depto)
    
    print("Creating indicators dictionary...")
    con.execute(f"""
    COPY (
        SELECT DISTINCT id_indicador FROM (
            UNPIVOT (SELECT * FROM agg_radios LIMIT 1) ON COLUMNS(* EXCLUDE (link_radio)) INTO NAME id_indicador VALUE valor
        )
    ) TO '{output_dir}/dim_indicadores.csv' (FORMAT CSV, HEADER);
    """)

    print(f"Total time elapsed: {time.time() - start_time:.2f} seconds.")
    print("Done. DuckDB process is finished!")

if __name__ == "__main__":
    main()
