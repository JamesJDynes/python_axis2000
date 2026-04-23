import os

# Placeholder for common blocks or global state
# In a real application, these would be imported from a config module
SF_STATE = {
    'sf_dir_': '',
    'sf_ext_': '.nff',
    'el_names_': [],
    'at_wts_': [],
    'energy_': {}, # Using dict instead of pointer array
    'f1_': {},
    'f2_': {}
}

# --- Helper Functions ---

def file2string(filename):
    """Reads a file into a list of strings."""
    try:
        with open(filename, 'r') as f:
            return f.readlines()
    except IOError:
        return []

def str_columns(data):
    """
    Parses a list of strings containing columnar data into a 2D array.
    This is a simplified version.
    """
    parsed_data = []
    for line in data:
        parts = line.split()
        if parts:
            parsed_data.append(parts)

    # Transpose to match IDL's column-major expectation if needed,
    # but list of lists is usually row-major.
    # IDL: data[col, row]
    # Python: data[row][col]
    # We'll return a list of columns for easier indexing
    if not parsed_data:
        return []

    num_cols = len(parsed_data[0])
    columns = [[] for _ in range(num_cols)]
    for row in parsed_data:
        for i, val in enumerate(row):
            if i < num_cols:
                columns[i].append(val)
    return columns

def sf_init(sf_dir=''):
    """Initialize common block for module."""
    global SF_STATE

    if sf_dir:
        SF_STATE['sf_dir_'] = sf_dir

    SF_STATE['sf_ext_'] = '.nff'

    if not SF_STATE['el_names_']:
        # Search for data file
        fn = os.path.join(SF_STATE['sf_dir_'], 'elements.dat')

        if os.path.exists(fn):
            data = file2string(fn)
            cols = str_columns(data)

            if len(cols) >= 2:
                # Element names are in col 0, weights in col 1
                # Skip header row
                SF_STATE['el_names_'] = cols[0][1:]
                SF_STATE['at_wts_'] = [float(x) for x in cols[1][1:]]

                # Prepend dummy to align index with atomic number (1-based)
                SF_STATE['el_names_'].insert(0, '')
                SF_STATE['at_wts_'].insert(0, 0.0)
        else:
            print('Data file elements.dat not found!')

if __name__ == "__main__":
    # Test harness
    # Create dummy elements.dat for testing
    if not os.path.exists("elements.dat"):
        with open("elements.dat", "w") as f:
            f.write("Element_name: Atomic_weight:\n")
            f.write("H 1.008\n")
            f.write("O 15.999\n")

    print("--- Testing SF_INIT ---")
    sf_init()

    print("Element Names:", SF_STATE['el_names_'])
    print("Atomic Weights:", SF_STATE['at_wts_'])

    # Cleanup
    # os.remove("elements.dat")
