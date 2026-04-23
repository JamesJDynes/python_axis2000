import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def read_duv_stack(file=None, nof=False, **kwargs):
    """
    Reads a DUV microscope image stack, which consists of a .stk file
    listing a series of .dat image files.
    """
    if not file:
        fltr = "*.stk"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select DUV Stack file (*.stk)",
            filetypes=[("DUV Stack files", fltr), ("All files", "*.*")]
        )
    if not file:
        return 0

    data_path = os.path.dirname(file)

    # --- Read .stk file ---
    try:
        # The file contains: filename, energy
        stk_data = np.loadtxt(file, dtype=str, comments=';')
        if stk_data.ndim == 1: # Handle case with only one image
            stk_data = stk_data.reshape(1, -1)
            
        dat_files = stk_data[:, 0]
        ev = stk_data[:, 1].astype(float)
        n_files = len(dat_files)
    except Exception as e:
        print(f"Error reading stack list file {file}: {e}")
        return 0

    # --- Read first image to get dimensions ---
    # The IDL code calls read_ascii_img with skip=3
    first_file_path = os.path.join(data_path, dat_files[0])
    try:
        first_image = np.loadtxt(first_file_path, skiprows=3)
        ny, nx = first_image.shape
    except Exception as e:
        print(f"Error reading first image file {first_file_path}: {e}")
        return 0

    # --- Initialize stack and read all images ---
    # aXis convention is (nx, ny, n_images)
    image_stack = np.zeros((nx, ny, n_files))
    filename_ev_msec_list = []

    print(f"Assembling stack of {n_files} images...")
    for i in range(n_files):
        dat_path = os.path.join(data_path, dat_files[i])
        try:
            img_data = np.loadtxt(dat_path, skiprows=3)
            # Data is (ny, nx), transpose to (nx, ny) for aXis convention
            image_stack[:, :, i] = img_data.T
            filename_ev_msec_list.append(f"{dat_files[i]} {ev[i]:.2f} eV")
        except Exception as e:
            print(f"Warning: Could not read {dat_path}. Skipping. Error: {e}")
            continue

    # --- Save the stack ---
    # Populate global state for stack_wb
    AXIS_STATE['image_stack'] = image_stack
    AXIS_STATE['ev'] = ev
    AXIS_STATE['filename_ev_msec_list'] = filename_ev_msec_list
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = 0, nx - 1
    AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = 0, ny - 1

    output_filename = filedialog.asksaveasfilename(
        title="Save Binary Stack As...",
        initialfile=f"{ax_name(file)[1]}.ncb",
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
    )

    if output_filename:
        stack_wb(output_filename)
        return output_filename
    else:
        print("Stack saving cancelled.")
        return ''

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_duv_stack ---")

    # Create dummy files
    os.makedirs("test_duv", exist_ok=True)
    stk_file = "test.stk"
    with open(stk_file, "w") as f:
        f.write("img1.dat 280.0\n")
        f.write("img2.dat 281.0\n")

    # Create dummy .dat files with 3 header lines
    header = "Header 1\nHeader 2\nHeader 3\n"
    np.savetxt(os.path.join("test_duv", "img1.dat"), np.ones((5, 10)), header=header.strip(), comments='')
    np.savetxt(os.path.join("test_duv", "img2.dat"), np.full((5, 10), 2.0), header=header.strip(), comments='')

    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: stk_file
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.ncb"

    # Run the function
    result = read_duv_stack()

    if result:
        final_stack = AXIS_STATE.get('image_stack')
        print(f"\nFinal stack shape: {final_stack.shape}")
        # nx=10, ny=5, n_images=2
        assert final_stack.shape == (10, 5, 2)
        # Check if data was transposed and placed correctly
        assert np.all(final_stack[:, :, 0] == 1.0)
        assert np.all(final_stack[:, :, 1] == 2.0)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    import shutil
    if os.path.exists("test_duv"):
        shutil.rmtree("test_duv")
    if os.path.exists(stk_file):
        os.remove(stk_file)

    print("\nTest complete.")
