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
import sys

# Add current directory to path to import local modules
sys.path.append(os.getcwd())

from ncb_save import ncb_save
from stack_align import StackAligner

def test_idl_compat_ncb():
    print("Testing ncb_save with idl_compat=True...")
    nx, ny, nz = 10, 12, 5
    data = np.random.rand(nx, ny, nz).astype(np.float32)
    stack_data = {
        't': '3d',
        'd': data,
        'x': [0.0, 10.0],
        'y': [0.0, 12.0],
        'z': np.linspace(280, 290, nz),
        'filename_list': [f"img_{i}.tif" for i in range(nz)]
    }
    
    test_file = "compat_test.ncb"
    ncb_file = "test_verify.ncb"
    dat_file = "test_verify.dat"
    
    try:
        ncb_save(stack_data, file=ncb_file, idl_compat=True, silent=True)
        
        # Check .ncb file (should be headerless Little-Endian on Windows)
        # IDL readu on Windows uses native Little-Endian
        with open(ncb_file, 'rb') as f:
            data = np.fromfile(f, dtype='<f4')
            if len(data) == nx*ny*nz:
                print("PASSED: Binary data size is correct (headerless).")
            else:
                print(f"FAILED: Binary data size mismatch. Got {len(data)}, expected {nx*ny*nz}")
            
            if np.allclose(data[0], 123.456):
                 print("PASSED: Binary data matches Little-Endian as expected.")
            else:
                 print(f"FAILED: Binary data mismatch. Got {data[0]}, expected 123.456. Check endianness!")

        # Check .dat file structure
        # IDL readf handles tokens, but strings (filenames) expect one per line.
        # We now write energies one per line too.
        # Header (4 lines) + Energies (nz) + Filenames (nz) = 4 + 2*nz
        expected_lines = 4 + 2 * nz
        with open(dat_file, 'r') as f:
            lines = f.readlines()
            print(f"DEBUG: .dat file has {len(lines)} lines. (Expected {expected_lines})")
            if len(lines) == expected_lines:
                print("PASSED: .dat file line count is correct.")
            else:
                print("FAILED: .dat file line count mismatch.")
                for i, line in enumerate(lines):
                    print(f"  Line {i+1}: {line.strip()}")

    finally:
        if os.path.exists(ncb_file): os.remove(ncb_file)
        if os.path.exists(dat_file): os.remove(dat_file)

def test_stack_align_fill():
    print("\nTesting stack_align fill_value...")
    aligner = StackAligner()
    nx, ny, nz = 50, 50, 2
    data = np.ones((nx, ny, nz))
    # Shift image 1 by 5 pixels in X
    x_shifts = [0, 5]
    y_shifts = [0, 0]
    
    # Align with fill_value=0.0 (OD style)
    aligned = aligner.apply_shifts(data, x_shifts, y_shifts, fill_value=0.0)
    
    # Check pixels at the edge (they should be 0.0)
    # The pixels that were at 0..4 in X are now "new" and should be 0.0
    edge_slice = aligned[0:5, :, 1]
    if np.all(edge_slice == 0.0):
        print("PASSED: Edge pixels filled with 0.0 (OD-friendly)")
    else:
        print(f"FAILED: Edge pixels not 0.0. Sample value: {edge_slice[0,0]}")

if __name__ == "__main__":
    test_idl_compat_ncb()
    test_stack_align_fill()
