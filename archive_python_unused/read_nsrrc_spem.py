import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from nsrrc_spem_com import SPEM_STATE
except ImportError:
    SPEM_STATE = {}

def read_nsrrc_spem(file=None, nof=False, **kwargs):
    """
    Reads NSRRC SPEM data, which consists of a main text file listing
    metadata and a series of raw data files.
    """
    if not file:
        fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select NSRRC SPEM main file",
            filetypes=[("All files", fltr)]
        )
    if not file:
        return 0

    data_path = os.path.dirname(file)
    metadata = {}
    data_files = []

    # --- Read main metadata file ---
    try:
        with open(file, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' in line:
                    key, value = line.split('=', 1)
                    metadata[key.strip()] = value.strip()
                else:
                    # Assume lines without '=' are data file names
                    data_files.append(line)
        
        # Extract key parameters
        nx = int(metadata.get('x-pixels', 0))
        ny = int(metadata.get('y-pixels', 0))
        n_images = int(metadata.get('images', 0))
        energy_start = float(metadata.get('start-energy', 0.0))
        energy_step = float(metadata.get('energy-step', 0.0))
        
        if n_images == 0: n_images = len(data_files)
        if n_images == 0: raise ValueError("No data files listed or specified.")

    except Exception as e:
        print(f"Error reading main file {file}: {e}")
        return 0

    # --- Initialize stack and read all data files ---
    # aXis convention is (nx, ny, n_images)
    image_stack = np.zeros((nx, ny, n_images))
    ev = energy_start + np.arange(n_images) * energy_step

    print(f"Assembling stack of {n_images} images...")
    for i in range(n_images):
        raw_path = os.path.join(data_path, data_files[i])
        try:
            # Assuming 16-bit unsigned integer raw data
            img_data = np.fromfile(raw_path, dtype=np.uint16).reshape(ny, nx)
            # Data is (ny, nx), transpose to (nx, ny) for aXis convention
            image_stack[:, :, i] = img_data.T
        except Exception as e:
            print(f"Warning: Could not read {raw_path}. Skipping. Error: {e}")
            continue

    # --- Create aXis 3D Structure ---
    s = {
        't': '3d',
        'x': np.arange(nx),
        'y': np.arange(ny),
        'z': ev,
        'd': image_stack,
        'xl': 'x-pixels',
        'yl': 'y-pixels',
        'zl': 'Energy (eV)',
        'dl': f"{os.path.basename(file)} Stack"
    }
    return s

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_nsrrc_spem ---")

    # Create dummy files
    os.makedirs("test_spem_stack", exist_ok=True)
    main_file = "test_spem.txt"
    
    with open(main_file, "w") as f:
        f.write("x-pixels = 64\n")
        f.write("y-pixels = 50\n")
        f.write("images = 3\n")
        f.write("start-energy = 280.0\n")
        f.write("energy-step = 1.0\n")
        f.write("\n")
        f.write("data/img_01.raw\n")
        f.write("data/img_02.raw\n")
        f.write("data/img_03.raw\n")

    os.makedirs(os.path.join("test_spem_stack", "data"), exist_ok=True)
    for i in range(1, 4):
        raw_path = os.path.join("test_spem_stack", "data", f"img_0{i}.raw")
        np.full((50, 64), i, dtype=np.uint16).tofile(raw_path)

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    # Point the dialog to the main file, but the script will find the data
    # in the subdirectory relative to the main file's location.
    # To make this work in the test, we place the main file inside the test dir.
    main_file_path = os.path.join("test_spem_stack", main_file)
    os.rename(main_file, main_file_path)
    filedialog.askopenfilename = lambda **kwargs: main_file_path

    # Run the function
    result = read_nsrrc_spem()

    if result:
        assert result['t'] == '3d'
        assert result['d'].shape == (64, 50, 3)
        assert np.all(result['d'][:, :, 2] == 3)
        assert np.isclose(result['z'][1], 281.0)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    import shutil
    if os.path.exists("test_spem_stack"):
        shutil.rmtree("test_spem_stack")

    print("\nTest complete.")
