import numpy as np
import os
import struct
from ncb_load import ncb_load

def test_ncb_load_scaling():
    print("\n--- Testing ncb_load with IDL scaling ---")
    
    nx, ny, nz = 10, 10, 5
    scale = 100.0
    
    # 1. Create dummy stack (raw intensity = 330000, should be 3300 after scaling)
    # Using float32 for simplicity in test, or int16
    data = np.full((nx, ny, nz), 3300.0 * scale, dtype=np.float32)
    
    ncb_file = "test_scale.ncb"
    dat_file = "test_scale.dat"
    
    try:
        # Save raw binary (Little-Endian, Column-major)
        with open(ncb_file, 'wb') as f:
            data.flatten(order='F').astype('<f4').tofile(f)
            
        # Create .dat file
        with open(dat_file, 'w') as f:
            f.write(f"{nx} {ny} {scale}\n")
            f.write("0.0 10.0\n")
            f.write("0.0 10.0\n")
            f.write(f"{nz}\n")
            # Energies (one per line)
            for e in [280, 281, 282, 283, 284]:
                f.write(f"{e}\n")
            # Filenames
            for i in range(nz):
                f.write(f"img_{i}.tif\n")
                
        # Load
        res = ncb_load(ncb_file, silent=False)
        
        if res == 0:
            print("FAILED: ncb_load returned 0")
            return
            
        loaded_data = res['d']
        val = loaded_data[0,0,0]
        
        print(f"Loaded value: {val} (Raw was {3300.0 * scale})")
        
        if np.allclose(val, 3300.0):
            print("PASSED: Intensity correctly scaled by 100.0")
        else:
            print(f"FAILED: Intensity mismatch. Expected 3300.0, got {val}")
            
        # Check energy
        if np.allclose(res['z'][0], 280.0):
            print("PASSED: Energy axis correctly loaded from .dat")
        else:
            print(f"FAILED: Energy axis mismatch. Got {res['z'][0]}, expected 280.0")

    finally:
        if os.path.exists(ncb_file): os.remove(ncb_file)
        if os.path.exists(dat_file): os.remove(dat_file)

if __name__ == "__main__":
    test_ncb_load_scaling()
