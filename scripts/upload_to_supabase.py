import duckdb
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

def main():
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("Please set DATABASE_URL in your .env file.")
        print("Example: postgresql://postgres.xxxx:password@aws-0-sa-east-1.pooler.supabase.com:6543/postgres")
        return

    workspace = str(Path(__file__).resolve().parent.parent)
    output_dir = os.path.join(workspace, "03_geospatial").replace('\\', '/')
    
    radios_parquet = f"{output_dir}/hechos_censales_radios.parquet"
    deptos_parquet = f"{output_dir}/hechos_censales_deptos.parquet"
    dicc_csv = f"{output_dir}/dim_indicadores.csv"

    print("Connecting to Supabase via DuckDB Postgres Extension...")
    con = duckdb.connect(':memory:')
    con.execute("INSTALL postgres;")
    con.execute("LOAD postgres;")
    
    print("Attaching Postgres database...")
    # Fix for duckdb postgres extension parsing URLs
    con.execute(f"ATTACH '{db_url}' AS supabase (TYPE postgres);")

    print("Creating tables and uploading data...")
    # 1. Dimension table
    con.execute("""
        CREATE TABLE IF NOT EXISTS supabase.dim_indicadores (
            id_indicador VARCHAR PRIMARY KEY
        );
    """)
    con.execute(f"""
        INSERT INTO supabase.dim_indicadores (id_indicador) 
        SELECT id_indicador FROM read_csv_auto('{dicc_csv}')
        ON CONFLICT DO NOTHING;
    """)
    print("dim_indicadores uploaded.")
    
    # 2. Facts tables
    con.execute("""
        CREATE TABLE IF NOT EXISTS supabase.hechos_censales_radios (
            link_radio VARCHAR,
            id_indicador VARCHAR,
            valor DOUBLE PRECISION,
            PRIMARY KEY (link_radio, id_indicador)
        );
    """)
    print("Uploading Radios facts... (this may take a minute)")
    con.execute(f"""
        INSERT INTO supabase.hechos_censales_radios 
        SELECT link_radio, id_indicador, CAST(valor AS DOUBLE) FROM read_parquet('{radios_parquet}')
        ON CONFLICT DO NOTHING;
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS supabase.hechos_censales_deptos (
            link_depto VARCHAR,
            id_indicador VARCHAR,
            valor DOUBLE PRECISION,
            PRIMARY KEY (link_depto, id_indicador)
        );
    """)
    print("Uploading Departamentos facts...")
    con.execute(f"""
        INSERT INTO supabase.hechos_censales_deptos 
        SELECT link_depto, id_indicador, CAST(valor AS DOUBLE) FROM read_parquet('{deptos_parquet}')
        ON CONFLICT DO NOTHING;
    """)
    
    print("Upload completed successfully!")

if __name__ == "__main__":
    main()
