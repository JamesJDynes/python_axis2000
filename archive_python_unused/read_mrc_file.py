import numpy as np
import struct

def read_mrc_file(filename):
    """
    Reads an MRC2014 format file, which is a standard for 3D electron microscopy data.

    This function interprets the 1024-byte header to determine the dimensions,
    data type, and byte order of the image stack.

    Args:
        filename (str): The path to the MRC file.

    Returns:
        tuple: A tuple containing:
            - image_stack (np.ndarray): The 3D data cube (Z, Y, X).
            - ev (np.ndarray): A simple index array for the Z-axis.
            - filename_ev_msec_list (list): A list of string labels for each slice.
        Returns (None, None, None) if the file cannot be read.
    """
    try:
        with open(filename, 'rb') as f:
            # --- 1. Read and Unpack the Header ---
            header_bytes = f.read(1024)
            
            # The first 12 bytes are NX, NY, NZ (3 integers)
            nx, ny, nz = struct.unpack_from('<3i', header_bytes, 0)
            
            # The 4th integer (offset 12) is the mode
            mode = struct.unpack_from('<i', header_bytes, 12)[0]
            
            # The 54th word (offset 212) is the machine stamp for endianness
            machst = struct.unpack_from('<4s', header_bytes, 212)[0]

            # Determine endianness from machine stamp
            endian = '<' # Default to little-endian
            # 0x44, 0x41, 0x00, 0x00 -> 'DA' on big-endian
            if machst == b'\x44\x41\x00\x00':
                endian = '>'
            
            # If endianness is different, re-unpack the necessary fields
            if endian == '>':
                nx, ny, nz = struct.unpack_from('>3i', header_bytes, 0)
                mode = struct.unpack_from('>i', header_bytes, 12)[0]

            # --- 2. Map MRC Mode to NumPy Data Type ---
            dtype_map = {
                0: np.int8,
                1: np.int16,
                2: np.float32,
                3: np.complex64, # (2x int16) - not fully supported here
                4: np.complex128, # (2x float32)
                6: np.uint16,
                16: np.uint8, # Non-standard but seen
            }
            
            if mode not in dtype_map:
                print(f"Error: MRC mode {mode} is not supported.")
                return None, None, None
            
            numpy_dtype = np.dtype(dtype_map[mode]).newbyteorder(endian)

            # --- 3. Read the Data Stack ---
            # The data starts after the header
            f.seek(1024)
            
            # Calculate the number of data points
            count = nx * ny * nz
            
            image_stack = np.fromfile(f, dtype=numpy_dtype, count=count)
            
            if image_stack.size != count:
                print(f"Error: File is truncated. Expected {count} data points, found {image_stack.size}.")
                return None, None, None

            # --- 4. Reshape the Data ---
            # MRC files are typically stored with Z varying fastest, then Y, then X.
            # Reshaping to (nz, ny, nx) matches the standard C-style (row-major)
            # memory layout that NumPy uses.
            image_stack = image_stack.reshape((nz, ny, nx))

            # --- 5. Generate Metadata ---
            # The original IDL script created a simple index for the energy vector.
            ev = np.arange(nz)
            filename_ev_msec_list = [f"Image {i}" for i in range(nz)]

            print(f"Successfully read MRC file: {filename}")
            print(f"Dimensions (Z,Y,X): ({nz}, {ny}, {nx})")
            print(f"Data Type (Mode {mode}): {numpy_dtype.name}")

            return image_stack, ev, filename_ev_msec_list

    except FileNotFoundError:
        print(f"Error: File not found at {filename}")
        return None, None, None
    except Exception as e:
        print(f"An error occurred while reading the MRC file: {e}")
        return None, None, None

if __name__ == '__main__':
    # This is a test harness. To use it, you need an actual MRC file.
    # Replace 'path/to/your/file.mrc' with a real file path.
    
    # Example usage:
    # mrc_file_path = 'path/to/your/file.mrc'
    # if os.path.exists(mrc_file_path):
    #     stack, energies, labels = read_mrc_file(mrc_file_path)
    #     if stack is not None:
    #         print("\n--- Test Result ---")
    #         print(f"Stack shape: {stack.shape}")
    #         print(f"Energy vector (first 5): {energies[:5]}")
    #         print(f"Labels (first 5): {labels[:5]}")
    #         # You could display a slice using matplotlib:
    #         # import matplotlib.pyplot as plt
    #         # plt.imshow(stack[stack.shape[0] // 2], cmap='gray')
    #         # plt.title("Center Slice")
    #         # plt.show()
    # else:
    #     print("Test file not found. Please update the path in the __main__ block.")

    print("read_mrc_file.py created. To test, provide a path to an MRC file in the main block.")
