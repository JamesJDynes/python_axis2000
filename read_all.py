import numpy as np
import struct
import os
from tkinter import filedialog, simpledialog

def read_all(defpath=None):
    """
    Reads a 3D binary data file (*.all), prompts the user for a slice range,
    and integrates the data over that range to produce a 2D image.

    This is a Python conversion of the IDL procedure READ_ALL.

    Args:
        defpath (str, optional): The default path for the file dialog.

    Returns:
        dict: An AXIS-compatible dictionary containing the 2D summed data,
              or None if the operation is canceled or fails.
    """
    
    filepath = filedialog.askopenfilename(
        initialdir=defpath,
        title="Select Time-of-Flight data file",
        filetypes=[("All files", "*.all")]
    )
    
    if not filepath:
        return None # User cancelled

    try:
        with open(filepath, 'rb') as f:
            # 1. Read the 6-integer header
            # IDL 'long' is typically a 4-byte integer.
            header_format = '<6i' # Little-endian, 6 integers
            header_size = struct.calcsize(header_format)
            header_bytes = f.read(header_size)
            
            if len(header_bytes) < header_size:
                print("Error: File is too small to contain a valid header.")
                return None
                
            head_x, head_y, head_z, _, _, _ = struct.unpack(header_format, header_bytes)

            # 2. Read the main data block
            expected_points = head_x * head_y * head_z
            data = np.fromfile(f, dtype=np.int32, count=expected_points)

            if data.size < expected_points:
                print(f"Error: File is truncated. Expected {expected_points} data points, found {data.size}.")
                return None

        # 3. Reshape the data into a 3D array
        # IDL's REFORM(a, x, y, z) creates a column-major array.
        # To match this when reading a flat stream, we use order='F' (Fortran/column-major).
        # The shape should be (x, y, z).
        b = data.reshape((head_x, head_y, head_z), order='F')

        # 4. Get user input for slicing range
        t_start = simpledialog.askinteger("Input", "Start Slice (t_start):", initialvalue=0)
        if t_start is None: return None
        
        t_stop = simpledialog.askinteger("Input", "End Slice (t_stop):", initialvalue=head_z - 1)
        if t_stop is None: return None
        
        # Ensure range is valid
        t_start = max(0, t_start)
        t_stop = min(head_z - 1, t_stop)
        if t_start > t_stop:
            t_start, t_stop = t_stop, t_start

        # 5. Sum the data over the selected slices
        # We are summing along the 'z' axis (axis=2)
        c = np.sum(b[:, :, t_start:t_stop+1], axis=2, dtype=float)

        # 6. Create the output data structure
        filename = os.path.basename(filepath)
        data_struct = {
            't': '2d',
            'd': c,
            'x': np.arange(head_x),
            'y': np.arange(head_y),
            'xl': 'x (pixels)',
            'yl': 'y (pixels)',
            'dl': f"{filename} sum from {t_start} to {t_stop}"
        }
        
        return data_struct

    except Exception as e:
        print(f"An error occurred while reading the file: {e}")
        return None

if __name__ == '__main__':
    # --- Test Harness ---
    dummy_filename = "test.all"
    nx, ny, nz = 10, 20, 30

    try:
        # Create a dummy binary file
        with open(dummy_filename, "wb") as f:
            # Write header
            header = struct.pack('<6i', nx, ny, nz, 0, 0, 0)
            f.write(header)
            
            # Create known 3D data
            test_data = np.arange(nx * ny * nz, dtype=np.int32).reshape((nx, ny, nz), order='F')
            f.write(test_data.tobytes(order='F'))

        print(f"--- Testing read_all with dummy file '{dummy_filename}' ---")
        
        # Mock the dialogs to return predefined values for the test
        filedialog.askopenfilename = lambda **kwargs: dummy_filename
        simpledialog.askinteger = lambda title, prompt, **kwargs: 5 if 'start' in prompt.lower() else 15

        # Run the function
        result = read_all()
        
        if result is not None:
            print("Function executed successfully.")
            print(f"Resulting data shape: {result['d'].shape}")
            
            # Verify the result
            expected_sum = np.sum(test_data[:, :, 5:16], axis=2)
            assert result['d'].shape == (nx, ny)
            assert np.array_equal(result['d'], expected_sum)
            print("Data verification PASSED.")
            
        else:
            print("Test FAILED: read_all returned None.")

    finally:
        # Clean up the dummy file
        if os.path.exists(dummy_filename):
            os.remove(dummy_filename)
            print(f"Removed dummy file '{dummy_filename}'.")
