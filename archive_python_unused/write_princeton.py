import numpy as np
import struct
import os

def write_princeton(filename, data):
    """
    Writes a 2D image to a Princeton Instruments SPE file (v2.5).

    This is a Python conversion of the IDL procedure WRITE_PRINCETON.

    Args:
        filename (str): The path to the output .spe file.
        data (np.ndarray): The 2D image data to write.
    """
    if not filename:
        print("Error: No filename provided.")
        return
    if not isinstance(data, np.ndarray) or data.ndim != 2:
        print("Error: Input data must be a 2D NumPy array.")
        return

    # --- Prepare Header ---
    # The SPE header is 4100 bytes.
    header = bytearray(4100)

    # Get data dimensions
    ny, nx = data.shape # Numpy is (rows, cols) -> (y, x)

    # Map numpy dtype to SPE data type code
    dtype_map = {
        np.float32: 0,
        np.int32: 1,
        np.int16: 3,
        np.uint16: 6,
    }
    datatype = dtype_map.get(data.dtype.type)
    if datatype is None:
        print(f"Warning: Unsupported data type {data.dtype}. Converting to float32.")
        data = data.astype(np.float32)
        datatype = 0

    # --- Pack Header Fields ---
    # struct.pack_into(format, buffer, offset, v1, v2, ...)
    
    # Bytes 42-43: xdim
    struct.pack_into('<H', header, 42, nx)
    # Bytes 656-657: ydim
    struct.pack_into('<H', header, 656, ny)
    
    # Bytes 108-109: datatype
    struct.pack_into('<h', header, 108, datatype)
    
    # Bytes 0-1: Controller/Software Version (dummy values)
    struct.pack_into('<h', header, 0, 3) # WinView/WinSpec
    
    # Bytes 6-9: Exposure time
    struct.pack_into('<f', header, 6, 1.0) # Dummy exposure time
    
    # Bytes 190-191: numframes
    struct.pack_into('<h', header, 190, 1)
    
    # Bytes 1446-1447: noscan
    struct.pack_into('<h', header, 1446, -1) # -1 for no scan

    # --- Write File ---
    try:
        with open(filename, 'wb') as f:
            # Write header
            f.write(header)
            
            # Write data
            # The data is written as a flat array.
            # The order should match how it's read.
            # Assuming standard row-major order.
            f.write(data.tobytes())
            
        print(f"Successfully wrote SPE file: {filename}")

    except Exception as e:
        print(f"Error writing SPE file: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing write_princeton ---")

    # Create dummy data
    nx, ny = 128, 128
    test_data = np.arange(nx * ny, dtype=np.int16).reshape(ny, nx)
    
    dummy_file = "test_output.spe"

    # Run the function
    write_princeton(dummy_file, test_data)

    # Verification
    if os.path.exists(dummy_file):
        print(f"File '{dummy_file}' created.")
        
        # Read back the header to verify
        with open(dummy_file, 'rb') as f:
            header_bytes = f.read(4100)
        
        # Unpack some key fields
        read_nx = struct.unpack_from('<H', header_bytes, 42)[0]
        read_ny = struct.unpack_from('<H', header_bytes, 656)[0]
        read_type = struct.unpack_from('<h', header_bytes, 108)[0]
        
        print(f"  Read dimensions: {read_nx}x{read_ny}")
        print(f"  Read datatype code: {read_type}")
        
        assert read_nx == nx
        assert read_ny == ny
        assert read_type == 3 # int16
        
        print("Test passed.")
        
        # Cleanup
        os.remove(dummy_file)
    else:
        print("Test failed: File not created.")

    print("\nTest complete.")
