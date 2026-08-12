# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

import numpy as np
import os
import struct
from stack_rb import stack_rb
from axis_com import AXIS_STATE

def test_stack_rb_float_scaling():
    print("\n--- Testing stack_rb with Float32 and Positive Scale ---")
    
    nx, ny, nz = 10, 10, 5
    scale = 100.0
    
    # 1. Create dummy stack (raw intensity = 3300 * 100 = 330000)
    # BUT stored as float32 in the file
    expected_val = 3300.0
    raw_val = expected_val * scale
    data = np.full((nx, ny, nz), raw_val, dtype=np.float32)
    
    ncb_file = "rb_test.ncb"
    dat_file = "rb_test.dat"
    
    try:
        # Save raw binary (Little-Endian, Column-major, float32)
        with open(ncb_file, 'wb') as f:
            data.flatten(order='F').astype('<f4').tofile(f)
            
        # Create .dat file with positive scale
        with open(dat_file, 'w') as f:
            f.write(f"{nx} {ny} {scale}\n")
            f.write("0.0 10.0\n")
            f.write("0.0 10.0\n")
            f.write(f"{nz}\n")
            f.write("280 281 282 283 284\n")
            for i in range(nz):
                f.write(f"img_{i}.tif\n")
                
        # Run stack_rb (requires AXIS_STATE to be present)
        # We pass the file via a mock or just calling it directly if supported
        # stack_rb() usually prompts for a file, so we need to mock the dialog
        from tkinter import filedialog
        filedialog.askopenfilename = lambda **kwargs: ncb_file
        
        stack_rb(silent=False)
        
        loaded_data = AXIS_STATE.get('image_stack')
        if loaded_data is None:
            print("FAILED: Stack not loaded into AXIS_STATE")
            return
            
        val = loaded_data[0,0,0]
        print(f"Loaded value: {val} (Raw was {raw_val})")
        
        # Check if DType was detected as float32 (size match)
        # and then scaled down by 100
        if np.allclose(val, expected_val):
            print("PASSED: stack_rb correctly identified Float32 and applied scaling.")
        else:
            print(f"FAILED: Value mismatch. Expected {expected_val}, got {val}")

    finally:
        if os.path.exists(ncb_file): os.remove(ncb_file)
        if os.path.exists(dat_file): os.remove(dat_file)

if __name__ == "__main__":
    test_stack_rb_float_scaling()
