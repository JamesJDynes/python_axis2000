import numpy as np
import os
from tkinter import filedialog, simpledialog
from PIL import Image

# Placeholder for common blocks or global state
try:
    from nsrrc_peem_com import PEEM_STATE
except ImportError:
    PEEM_STATE = {}

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    return simpledialog.askfloat(prompt, prompt, initialvalue=val)

def read_nsrrc_peem(file=None, nof=False, stack=False, **kwargs):
    """
    Reads NSRRC PEEM data, either a single image or a stack.
    """
    if not file:
        if stack:
            filter_str = "*.hdr"
            title = "Select PEEM stack header file"
        else:
            filter_str = "*.*"
            title = "Select PEEM image file"
        
        file = filedialog.askopenfilename(title=title, filetypes=[("PEEM files", filter_str)])
    
    if not file:
        return 0

    # --- Single Image Mode ---
    if not stack:
        try:
            # Try opening with PIL first for standard formats like TIF
            with Image.open(file) as img:
                d = np.array(img)
                ny, nx = d.shape
        except Exception:
            # If PIL fails, assume it's a raw binary file
            nx = int(PEEM_STATE.get('PEEM_nx', 512))
            ny = int(PEEM_STATE.get('PEEM_ny', 512))
            try:
                d = np.fromfile(file, dtype=np.uint16).reshape(ny, nx)
            except Exception as e:
                print(f"Error reading raw image file {file}: {e}")
                return 0
        
        # Transpose to aXis convention (nx, ny)
        d_transposed = d.T
        
        s = {
            't': '2d',
            'x': np.arange(nx),
            'y': np.arange(ny),
            'd': d_transposed.astype(float),
            'dl': os.path.basename(file)
        }
        return s

    # --- Stack Mode ---
    try:
        with open(file, 'r') as f:
            lines = f.readlines()
            # Parse header: nx, ny, n_images, start_E, stop_E
            nx = int(lines[0].strip())
            ny = int(lines[1].strip())
            n_images = int(lines[2].strip())
            energy_start = float(lines[3].strip())
            energy_stop = float(lines[4].strip())
    except (IOError, ValueError, IndexError) as e:
        print(f"Error reading header file {file}: {e}")
        return 0

    # --- Construct file list and load stack ---
    data_path = os.path.dirname(file)
    base_name = os.path.splitext(os.path.basename(file))[0]
    
    image_stack = np.zeros((nx, ny, n_images))
    ev = np.linspace(energy_start, energy_stop, n_images)

    print(f"Assembling stack of {n_images} images...")
    for i in range(n_images):
        # Assumes raw files are named like 'basename_0001'
        raw_name = f"{base_name}_{i+1:04d}"
        raw_path = os.path.join(data_path, raw_name)
        
        if not os.path.exists(raw_path):
            print(f"Warning: File not found, skipping: {raw_path}")
            continue

        try:
            img_data = np.fromfile(raw_path, dtype=np.uint16).reshape(ny, nx)
            image_stack[:, :, i] = img_data.T # Transpose
        except Exception as e:
            print(f"Warning: Could not read {raw_path}. Skipping. Error: {e}")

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
        'dl': f"{base_name} Stack"
    }
    return s

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_nsrrc_peem ---")

    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()

    # --- Test 1: Single Image Mode (raw binary) ---
    print("\n1. Testing Single Image Mode...")
    dummy_raw_file = "single_peem.raw"
    np.arange(100 * 120, dtype=np.uint16).reshape(120, 100).tofile(dummy_raw_file)
    PEEM_STATE['PEEM_nx'] = 100
    PEEM_STATE['PEEM_ny'] = 120
    
    filedialog.askopenfilename = lambda **kwargs: dummy_raw_file
    result_single = read_nsrrc_peem(stack=False)
    if result_single:
        assert result_single['t'] == '2d'
        assert result_single['d'].shape == (100, 120)
        print("  Single image mode test passed.")
    os.remove(dummy_raw_file)

    # --- Test 2: Stack Mode ---
    print("\n2. Testing Stack Mode...")
    os.makedirs("test_peem_stack", exist_ok=True)
    hdr_file = os.path.join("test_peem_stack", "stack.hdr")
    with open(hdr_file, "w") as f:
        f.write("64\n64\n3\n280.0\n282.0\n")
    
    for i in range(1, 4):
        raw_path = os.path.join("test_peem_stack", f"stack_{i:04d}")
        np.full((64, 64), i, dtype=np.uint16).tofile(raw_path)

    filedialog.askopenfilename = lambda **kwargs: hdr_file
    result_stack = read_nsrrc_peem(stack=True)
    if result_stack:
        assert result_stack['t'] == '3d'
        assert result_stack['d'].shape == (64, 64, 3)
        assert np.all(result_stack['d'][:, :, 2] == 3)
        print("  Stack mode test passed.")

    # Cleanup
    import shutil
    if os.path.exists("test_peem_stack"):
        shutil.rmtree("test_peem_stack")
    
    print("\nTest complete.")
