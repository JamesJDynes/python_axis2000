import numpy as np
import struct
import os

def write_mrc_file(filename, data, voxel_size=1.0):
    """
    Writes a 3D data stack to an MRC file.

    This is a Python conversion of the IDL procedure WRITE_MRC_FILE.

    Args:
        filename (str): The path to the output .mrc file.
        data (np.ndarray): The 3D data stack to write. Assumed to be in
                           (nx, ny, nz) or (X, Y, Z) order.
        voxel_size (float or tuple): The size of a voxel in Angstroms.
                                     If a float, assumes isotropic voxels.
                                     If a tuple, should be (vx, vy, vz).
    """
    if not filename:
        print("Error: No filename provided.")
        return

    if not isinstance(data, np.ndarray) or data.ndim != 3:
        print("Error: Input data must be a 3D NumPy array.")
        return

    # --- Prepare Header ---
    # The MRC header is 1024 bytes (256 long words of 4 bytes each).
    header = bytearray(1024)

    # Get data dimensions (nx, ny, nz) from aXis convention
    nx, ny, nz = data.shape

    # Map numpy dtype to MRC mode
    dtype_map = {
        np.int8: 0,
        np.int16: 1,
        np.float32: 2,
        # np.complex64: 4, # Not handled in this simple version
        np.uint16: 6,
    }
    mode = dtype_map.get(data.dtype.type)
    if mode is None:
        print(f"Warning: Unsupported data type {data.dtype}. Converting to float32.")
        data = data.astype(np.float32)
        mode = 2

    # --- Pack Header Fields ---
    # struct.pack_into(format, buffer, offset, v1, v2, ...)
    
    # Bytes 1-12: Dimensions (NX, NY, NZ)
    struct.pack_into('<3i', header, 0, nx, ny, nz)
    
    # Bytes 13-16: Mode
    struct.pack_into('<i', header, 12, mode)
    
    # Bytes 17-28: Start coordinates (NXSTART, NYSTART, NZSTART) - usually 0
    struct.pack_into('<3i', header, 16, 0, 0, 0)
    
    # Bytes 29-40: Grid size (MX, MY, MZ)
    struct.pack_into('<3i', header, 28, nx, ny, nz)
    
    # Bytes 41-52: Cell dimensions (cella)
    if isinstance(voxel_size, (int, float)):
        vx = vy = vz = float(voxel_size)
    else:
        vx, vy, vz = map(float, voxel_size)
    struct.pack_into('<3f', header, 40, nx * vx, ny * vy, nz * vz)
    
    # Bytes 53-64: Cell angles (cellb) - usually 90, 90, 90
    struct.pack_into('<3f', header, 52, 90.0, 90.0, 90.0)
    
    # Bytes 65-76: Axis mapping (MAPC, MAPR, MAPS)
    # 1,2,3 for X,Y,Z
    struct.pack_into('<3i', header, 64, 1, 2, 3)
    
    # Bytes 77-88: Min, Max, Mean density
    dmin = np.min(data)
    dmax = np.max(data)
    dmean = np.mean(data)
    struct.pack_into('<3f', header, 76, dmin, dmax, dmean)
    
    # Bytes 89-92: Space group number (usually 0 or 1 for images)
    struct.pack_into('<i', header, 88, 0)
    
    # Bytes 93-196: Not used or specific metadata
    
    # Bytes 197-208: Origin
    struct.pack_into('<3f', header, 196, 0.0, 0.0, 0.0)
    
    # Bytes 209-220: MAP and machine stamp
    # 'MAP '
    struct.pack_into('4s', header, 208, b'MAP ')
    # Machine stamp (little-endian for PC)
    struct.pack_into('<i', header, 212, 0x00004441)

    # Bytes 221-224: RMS deviation
    rms = np.std(data)
    struct.pack_into('<f', header, 220, rms)
    
    # Bytes 225-304: Labels (10 labels of 80 chars each)
    label = f"Created by aXis2000 Python conversion. Shape: {nx}x{ny}x{nz}".encode('utf-8')
    struct.pack_into('80s', header, 224, label)

    # --- Write Data ---
    try:
        with open(filename, 'wb') as f:
            # Write header
            f.write(header)
            
            # Write data
            # MRC format expects data in (Z, Y, X) order.
            # Our data is (X, Y, Z). We need to transpose.
            # Transpose from (nx, ny, nz) to (nz, ny, nx)
            data_to_write = data.transpose(2, 1, 0)
            
            # Write the flattened array to file
            f.write(data_to_write.tobytes())
            
        print(f"Successfully wrote MRC file: {filename}")

    except Exception as e:
        print(f"Error writing MRC file: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing write_mrc_file ---")

    # Create dummy data
    nx, ny, nz = 10, 20, 5
    test_data = np.arange(nx * ny * nz, dtype=np.float32).reshape(nx, ny, nz)
    
    dummy_file = "test_output.mrc"

    # Run the function
    write_mrc_file(dummy_file, test_data, voxel_size=(1.5, 1.5, 2.0))

    # Verification
    if os.path.exists(dummy_file):
        print(f"File '{dummy_file}' created.")
        
        # Read back the header to verify
        with open(dummy_file, 'rb') as f:
            header_bytes = f.read(1024)
        
        # Unpack some key fields
        read_nx, read_ny, read_nz = struct.unpack_from('<3i', header_bytes, 0)
        read_mode = struct.unpack_from('<i', header_bytes, 12)[0]
        
        print(f"  Read dimensions: {read_nx}x{read_ny}x{read_nz}")
        print(f"  Read mode: {read_mode}")
        
        assert read_nx == nx
        assert read_ny == ny
        assert read_nz == nz
        assert read_mode == 2 # float32
        
        print("Test passed.")
        
        # Cleanup
        os.remove(dummy_file)
    else:
        print("Test failed: File not created.")

    print("\nTest complete.")
