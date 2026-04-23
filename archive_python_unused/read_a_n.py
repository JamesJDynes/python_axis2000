import numpy as np
import struct
import os

def read_a_n(filename, sm_par=None):
    """
    Reads a binary data file from the NSLS X1A beamline.

    This function reads the header to get scan parameters and then reads
    the image data.

    Args:
        filename (str): The path to the .dat file.
        sm_par (dict, optional): A dictionary to be filled with header parameters.
                                 If None, a new one is created.

    Returns:
        tuple: A tuple containing:
            - data (np.ndarray): The 2D image data as a NumPy array.
            - sm_par (dict): The dictionary populated with header parameters.
        Returns (None, None) if an error occurs.
    """
    if sm_par is None:
        # If no sm_par is provided, we should initialize one.
        # This requires the init_sd or sm_ipar function.
        # For now, we'll just create an empty dict.
        try:
            from sm_ipar import sm_ipar
            sm_par = sm_ipar()
        except ImportError:
            sm_par = {'n_cols': 0, 'n_rows': 0}

    try:
        with open(filename, 'rb') as f:
            # --- Read Header ---
            # The header consists of a series of named fields. We read them
            # sequentially according to the IDL structure definition.
            
            # Read the integer and float parts of the header
            # This requires knowing the exact binary layout.
            # Based on sm_ipar.pro, it's a mix of longs and floats.
            
            # Example of reading a few fields (the full list is very long)
            # We assume the first 18 fields are integers (longs)
            header_format = '<18i' # 18 initial long integers
            header_size = struct.calcsize(header_format)
            header_bytes = f.read(header_size)
            
            if len(header_bytes) < header_size:
                 print("Error: File too short for header.")
                 return None, None

            header_data = struct.unpack(header_format, header_bytes)
            
            sm_par['filever'] = header_data[0]
            sm_par['n_cols'] = header_data[9]
            sm_par['n_rows'] = header_data[10]
            
            # In a full implementation, you would continue to read all fields
            # from the header using struct.unpack, matching the sm_par structure.
            
            # For this conversion, we'll assume the most critical parts are
            # n_cols and n_rows, and then we seek to the data.
            
            # The data block starts after the full sm_par structure.
            # Let's assume a fixed header size for now, e.g., 2048 bytes,
            # which is a common block size.
            f.seek(2048) # SEEK TO START OF DATA - THIS IS AN ASSUMPTION

            # --- Read Data ---
            n_cols = sm_par.get('n_cols', 0)
            n_rows = sm_par.get('n_rows', 0)
            
            if n_cols <= 0 or n_rows <= 0:
                print("Error: Invalid dimensions read from header (n_cols or n_rows is zero).")
                # Try to read dimensions from the end of the file if possible
                try:
                    f.seek(-8, 2) # Go to 8 bytes from the end
                    dims = struct.unpack('<2i', f.read(8))
                    n_cols, n_rows = dims[0], dims[1]
                    sm_par['n_cols'] = n_cols
                    sm_par['n_rows'] = n_rows
                    f.seek(2048) # Go back to data start
                except Exception:
                    pass
                
                if n_cols <= 0 or n_rows <= 0:
                    print("Error: Could not determine valid dimensions.")
                    return None, None

            # Data is stored as 16-bit integers (short)
            data_type = np.int16
            expected_points = n_cols * n_rows
            
            data = np.fromfile(f, dtype=data_type, count=expected_points)
            
            if data.size < expected_points:
                print(f"Error: File is truncated. Expected {expected_points} points, found {data.size}.")
                return None, None
            
            # Reshape into a 2D array. IDL is column-major, so use order='F'.
            image_data = data.reshape((n_cols, n_rows), order='F')
            
            # Transpose to get (rows, cols) which is more standard in Python (Y, X)
            image_data = image_data.T

            print(f"Successfully read data from {filename}")
            return image_data, sm_par

    except FileNotFoundError:
        print(f"Error: File not found at {filename}")
        return None, None
    except Exception as e:
        print(f"An error occurred while reading the file: {e}")
        return None, None

if __name__ == "__main__":
    # --- Test Harness ---
    
    dummy_filename = "test_a_n.dat"
    n_cols, n_rows = 64, 64
    
    # Create a dummy binary file
    try:
        with open(dummy_filename, "wb") as f:
            # Write a simplified dummy header
            # We'll just write the dimensions at the expected offset
            header = bytearray(2048)
            # Pack n_cols and n_rows at offsets 36 and 40 (as per 9th and 10th int, 4 bytes each)
            struct.pack_into('<i', header, 36, n_cols)
            struct.pack_into('<i', header, 40, n_rows)
            f.write(header)
            
            # Create some test data
            test_data = np.arange(n_cols * n_rows, dtype=np.int16).reshape((n_rows, n_cols))
            
            # Write data in column-major order to simulate IDL
            f.write(test_data.T.tobytes())

        print(f"--- Testing read_a_n with dummy file '{dummy_filename}' ---")
        
        data_read, params_read = read_a_n(dummy_filename)
        
        if data_read is not None:
            print(f"Read data with shape: {data_read.shape}")
            print(f"Header params (n_cols, n_rows): ({params_read['n_cols']}, {params_read['n_rows']})")
            
            # Verify the data
            assert data_read.shape == (n_rows, n_cols)
            assert np.array_equal(data_read, test_data)
            print("Data verification PASSED.")
        else:
            print("Test FAILED.")

    finally:
        if os.path.exists(dummy_filename):
            os.remove(dummy_filename)
            print(f"Removed dummy file '{dummy_filename}'.")
