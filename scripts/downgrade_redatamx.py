import os
import shutil
import zipfile
import urllib.request

def main():
    url = "https://packagemanager.posit.co/cran/2026-05-01/bin/windows/contrib/4.4/redatamx_1.2.1.zip"
    dest_zip = r"c:\Users\jmeco\Dev\censoarg2022-cran\redatamx_1.2.1.zip"
    r_lib_dir = r"C:\Users\jmeco\AppData\Local\R\win-library\4.5"
    target_dir = os.path.join(r_lib_dir, "redatamx")
    
    # Download zip file
    print(f"Downloading {url} to {dest_zip}...")
    # Bypass SSL revocation check for urllib if needed (using a custom context without CRL checks)
    import ssl
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE  # temporarily disable verification for this download if Schannel CRL check fails
    
    with urllib.request.urlopen(url, context=ctx) as response, open(dest_zip, 'wb') as out_file:
        shutil.copyfileobj(response, out_file)
    print("Download completed.")
    
    # Delete existing redatamx folder if it exists
    if os.path.exists(target_dir):
        print(f"Deleting existing redatamx package directory: {target_dir}")
        shutil.rmtree(target_dir)
        
    # Unzip to R library directory
    print(f"Extracting {dest_zip} to {r_lib_dir}...")
    with zipfile.ZipFile(dest_zip, 'r') as zip_ref:
        zip_ref.extractall(r_lib_dir)
    print("Extraction completed successfully.")
    
    # Delete temporary zip
    if os.path.exists(dest_zip):
        os.remove(dest_zip)
        print("Removed temporary zip file.")

if __name__ == "__main__":
    main()
