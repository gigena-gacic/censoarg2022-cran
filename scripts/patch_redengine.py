# scripts/patch_redengine.py
import os
import shutil

def main():
    path = r"C:\Users\jmeco\AppData\Local\R\win-library\4.5\redatamx\redengine\libredengine-1.2.1-final.dll"
    bak_path = path + ".bak"
    
    if not os.path.exists(path):
        print(f"Error: DLL file not found at {path}")
        return
        
    # Create backup
    if not os.path.exists(bak_path):
        print(f"Creating backup of DLL to {bak_path}")
        shutil.copy(path, bak_path)
        
    # Read bytes
    with open(path, "rb") as f:
        data = bytearray(f.read())
        
    # Check current values
    offset = 0x10CC61
    original_bytes = bytearray([0x64, 0x00, 0x00, 0x00])
    patched_bytes = bytearray([0xFF, 0xFF, 0xFF, 0x7F])
    
    current_bytes = data[offset:offset+4]
    print(f"Current bytes at offset 0x{offset:X}: {[hex(b) for b in current_bytes]}")
    
    if current_bytes == patched_bytes:
        print("Engine is already patched!")
        return
        
    # Patch bytes
    data[offset] = 0xFF
    data[offset+1] = 0xFF
    data[offset+2] = 0xFF
    data[offset+3] = 0x7F
    
    # Write back
    with open(path, "wb") as f:
        f.write(data)
        
    print("Engine patched successfully!")

if __name__ == "__main__":
    main()
