import numpy as np
import os

def zstack_read_mapper(filename):
    """
    Reads a .map file from the 'Mapper' program, which contains image
    alignment shifts.

    This is a Python conversion of the IDL procedure ZSTACK_READ_MAPPER.

    Args:
        filename (str): The path to the .map file.

    Returns:
        tuple: A tuple containing (indices, shifts, parameters), where:
               indices (np.ndarray): Array of image indices.
               shifts (np.ndarray): Array of shape (2, N) with X and Y shifts.
               parameters (dict): Dictionary of parameters from the header.
               Returns (None, None, None) on failure.
    """
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found.")
        return None, None, None

    parameters = {}
    data_lines = []
    in_data_block = False

    try:
        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                
                if in_data_block:
                    data_lines.append(line)
                elif line.startswith(';'):
                    # It's a parameter line
                    parts = line[1:].split('=')
                    if len(parts) == 2:
                        key = parts[0].strip()
                        value = parts[1].strip()
                        # Try to convert value to number if possible
                        try:
                            if '.' in value:
                                parameters[key] = float(value)
                            else:
                                parameters[key] = int(value)
                        except ValueError:
                            parameters[key] = value
                elif "Index" in line and "X-shift" in line:
                    # This is the header for the data block
                    in_data_block = True

        if not data_lines:
            print("Error: No data block found in file.")
            return None, None, None

        # Parse the data block
        data = np.loadtxt(data_lines)
        
        # Split into indices and shifts
        indices = data[:, 0].astype(int)
        # Shifts are the remaining columns (X, Y)
        shifts = data[:, 1:3].T # Transpose to get shape (2, N)

        return indices, shifts, parameters

    except Exception as e:
        print(f"Error reading mapper file: {e}")
        return None, None, None

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing zstack_read_mapper ---")

    # Create a dummy .map file
    dummy_file = "test_shifts.map"
    with open(dummy_file, "w") as f:
        f.write("; Npts = 3\n")
        f.write("; Npars = 2\n")
        f.write("; Reference = 1\n")
        f.write("\n")
        f.write(" Index     X-shift     Y-shift\n")
        f.write("     0       0.000       0.000\n")
        f.write("     1       1.520      -2.110\n")
        f.write("     2      -0.750       0.500\n")

    # Run the function
    indices, shifts, params = zstack_read_mapper(dummy_file)

    if indices is not None:
        print("\nSuccessfully read mapper file.")
        print(f"  Parameters: {params}")
        print(f"  Indices: {indices}")
        print(f"  Shifts (X, Y):\n{shifts}")
        
        # Verification
        assert params['Npts'] == 3
        assert params['Reference'] == 1
        assert shifts.shape == (2, 3)
        assert np.allclose(shifts[0], [0.0, 1.52, -0.75])
        assert np.allclose(shifts[1], [0.0, -2.11, 0.5])
        
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
