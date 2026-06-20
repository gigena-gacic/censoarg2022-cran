import os
import zipfile
from pathlib import Path

def main():
    workspace = str(Path(__file__).resolve().parent.parent)
    # Carpeta externa con los .zip de shapefiles del INDEC/IGN.
    # Configurable vía la variable de entorno SHAPES_DIR (ver .env.example).
    shapes_dir = os.environ.get("SHAPES_DIR", os.path.join(workspace, "01_raw", "shapes_src"))
    
    # Define directories
    dirs = {
        "raw_redatam": os.path.join(workspace, "01_raw", "redatam"),
        "raw_cartography": os.path.join(workspace, "01_raw", "cartography"),
        "processed_partitions": os.path.join(workspace, "02_processed", "partitions"),
        "geospatial_duckdb": os.path.join(workspace, "03_geospatial", "duckdb"),
        "documentation": os.path.join(workspace, "04_documentation"),
        "scripts": os.path.join(workspace, "scripts")
    }
    
    # Create directories
    for name, path in dirs.items():
        if not os.path.exists(path):
            os.makedirs(path)
            print(f"Created directory: {path}")
            
    # Unzip bases_censo2022_RedatamX.zip
    bases_zip = os.path.join(workspace, "bases_censo2022_RedatamX.zip")
    if os.path.exists(bases_zip):
        print(f"Unzipping {bases_zip} to {dirs['raw_redatam']}...")
        with zipfile.ZipFile(bases_zip, 'r') as zip_ref:
            zip_ref.extractall(dirs['raw_redatam'])
        print("Unzipped bases successfully.")
    else:
        print(f"Error: {bases_zip} not found!")

    # Unzip metadatos_censo2022_redatam.zip
    meta_zip = os.path.join(workspace, "metadatos_censo2022_redatam.zip")
    if os.path.exists(meta_zip):
        print(f"Unzipping {meta_zip} to {dirs['documentation']}...")
        with zipfile.ZipFile(meta_zip, 'r') as zip_ref:
            zip_ref.extractall(dirs['documentation'])
        print("Unzipped metadata successfully.")
    else:
        print(f"Error: {meta_zip} not found!")

    # Copy and unzip shapefiles from SHAPES_dir to raw_cartography
    if os.path.exists(shapes_dir):
        print(f"Processing shapefiles from {shapes_dir}...")
        for file in os.listdir(shapes_dir):
            if file.endswith(".zip"):
                src_path = os.path.join(shapes_dir, file)
                # Unzip directly into a subfolder of raw_cartography based on the zip file name
                folder_name = file.replace(".zip", "")
                dest_folder = os.path.join(dirs['raw_cartography'], folder_name)
                if not os.path.exists(dest_folder):
                    os.makedirs(dest_folder)
                
                print(f"Unzipping shapefile {file} to {dest_folder}...")
                with zipfile.ZipFile(src_path, 'r') as zip_ref:
                    zip_ref.extractall(dest_folder)
        print("Processed all shapefiles.")
    else:
        print(f"Error: Shapefile directory {shapes_dir} not found!")

if __name__ == "__main__":
    main()
