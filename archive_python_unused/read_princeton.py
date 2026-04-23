import numpy as np
import os
import struct
from tkinter import filedialog

# Import the header definition
try:
    from princeton_header_define import princeton_header_define
except ImportError:
    print("Warning: Could not import princeton_header_define. Using a fallback.")
    def princeton_header_define():
        return {f'field_{i}': 0 for i in range(50)}

def read_princeton(file=None, nof=False, **kwargs):
    """
    Reads a Princeton Instruments SPE binary file.
    """
    if not file:
        fltr = "*.spe"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select Princeton SPE file",
            filetypes=[("SPE files", fltr)]
        )
    if not file:
        return 0

    try:
        with open(file, 'rb') as f:
            # --- Read Header ---
            # The SPE header is 4100 bytes long.
            # We will unpack it piece by piece according to the spec.
            
            # Controller/Instrument specific
            f.seek(42)
            xdim = struct.unpack('<H', f.read(2))[0]
            f.seek(656)
            ydim = struct.unpack('<H', f.read(2))[0]
            
            f.seek(108)
            datatype = struct.unpack('<h', f.read(2))[0]
            
            f.seek(1446)
            num_frames = struct.unpack('<l', f.read(4))[0]

            # Determine numpy dtype from SPE datatype
            dtype_map = {
                0: np.float32,  # float
                1: np.int32,    # long
                2: np.int16,    # int
                3: np.uint16,   # unsigned int
            }
            if datatype not in dtype_map:
                raise ValueError(f"Unsupported SPE datatype: {datatype}")
            np_dtype = dtype_map[datatype]

            # --- Read Data ---
            f.seek(4100) # Data starts after the header
            
            num_pixels = xdim * ydim * num_frames
            data = np.fromfile(f, dtype=np_dtype, count=num_pixels)

            # --- Reshape and Create Structure ---
            if num_frames > 1:
                # 3D Stack
                # SPE format stores as Frame1(row1, row2...), Frame2(...)
                # Reshape to (n_frames, ydim, xdim) then transpose for aXis
                data = data.reshape(num_frames, ydim, xdim)
                d_transposed = data.transpose(2, 1, 0) # -> (x, y, z)
                
                s = {
                    't': '3d',
                    'x': np.arange(xdim),
                    'y': np.arange(ydim),
                    'z': np.arange(num_frames),
                    'd': d_transposed.astype(float),
                    'xl': 'x-pixels',
                    'yl': 'y-pixels',
                    'zl': 'frame',
                    'dl': os.path.basename(file)
                }
            else:
                # 2D Image
                data = data.reshape(ydim, xdim)
                d_transposed = data.T # -> (x, y)
                
                s = {
                    't': '2d',
                    'x': np.arange(xdim),
                    'y': np.arange(ydim),
                    'd': d_transposed.astype(float),
                    'xl': 'x-pixels',
                    'yl': 'y-pixels',
                    'dl': os.path.basename(file)
                }
        
        return s

    except Exception as e:
        print(f"Error reading SPE file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_princeton ---")

    # Create a dummy .spe file
    dummy_file = "test.spe"
    with open(dummy_file, "wb") as f:
        # Create a 4100-byte header filled with zeros
        header = bytearray(4100)
        
        # Write key metadata into the header
        xdim, ydim, num_frames = 10, 5, 1
        datatype = 3 # unsigned 16-bit int
        
        struct.pack_into('<H', header, 42, xdim)
        struct.pack_into('<H', header, 656, ydim)
        struct.pack_into('<h', header, 108, datatype)
        struct.pack_into('<l', header, 1446, num_frames)
        
        f.write(header)
        
        # Write data
        data = np.arange(xdim * ydim, dtype=np.uint16)
        f.write(data.tobytes())

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_princeton()

    if result:
        print("\nSuccessfully read SPE file.")
        print(f"  Data shape: {result['d'].shape}")
        
        # Verification
        assert result['t'] == '2d'
        assert result['d'].shape == (10, 5)
        # Check if data was reshaped and transposed correctly
        # Original data is arange. Reshaped to (5,10). Transposed to (10,5).
        # The value at original index 10 (row 1, col 0) should be at d[0,1]
        assert result['d'][0, 1] == 10
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
