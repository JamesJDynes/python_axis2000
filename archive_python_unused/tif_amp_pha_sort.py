import os
import shutil
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def tif_amp_pha_sort(file=None, amp_list=None, typ='amp', group_leader=None):
    """
    Sorts a folder with mixed amplitude (amp) & phase (pha) files into separate folders.
    """
    # --- Select Input Files ---
    defpath = r'Y:\data\XRM\stxm-maxIV\2023\23-10\ptycho\stack_circ_minus\TIF-files'
    
    # Use filedialog to select multiple files
    filename_list = filedialog.askopenfilenames(
        title="Select tif files in the stack",
        initialdir=defpath,
        filetypes=[("TIFF files", "*.tif"), ("All files", "*.*")]
    )
    
    if not filename_list:
        print("No files selected.")
        return []

    # Sort the selected files
    filename_list = sorted(list(filename_list))
    n_files = len(filename_list)

    # --- Filter files based on type ('amp' or 'pha') ---
    typ_list = []
    for file_path in filename_list:
        # Get filename without extension
        base_name = os.path.splitext(os.path.basename(file_path))[0]
        
        # Check if the last 3 characters match the type
        if base_name.endswith(f"_{typ}") or base_name.endswith(f"-{typ}"):
            typ_list.append(file_path)

    print(f"{len(typ_list)} '{typ}' files identified.")
    print(typ_list)

    # --- Copy files to a new folder ---
    if not typ_list:
        return []

    # Ask user for output directory
    outpath = filedialog.askdirectory(
        title=f"Select output folder for '{typ}' files"
    )
    
    if not outpath:
        print("No output directory selected. Aborting copy.")
        return typ_list

    print(f"Copying files to: {outpath}")
    for source_path in typ_list:
        try:
            basename = os.path.basename(source_path)
            dest_path = os.path.join(outpath, basename)
            print(f"  Copying {basename}...")
            shutil.copy2(source_path, dest_path)
        except Exception as e:
            print(f"    Error copying {basename}: {e}")

    return typ_list

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing tif_amp_pha_sort ---")
    
    # Create a dummy test environment
    os.makedirs("test_data", exist_ok=True)
    os.makedirs("test_output_amp", exist_ok=True)
    
    # Create dummy files
    dummy_files = [
        "test_data/scan_01_amp.tif",
        "test_data/scan_01_pha.tif",
        "test_data/scan_02_amp.tif",
        "test_data/scan_02_pha.tif",
        "test_data/scan_03_other.tif"
    ]
    for f in dummy_files:
        with open(f, "w") as fp:
            fp.write("dummy tiff")

    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    # Simulate user selecting all files in test_data
    filedialog.askopenfilenames = lambda **kwargs: [os.path.abspath(f) for f in dummy_files]
    # Simulate user selecting the output directory
    filedialog.askdirectory = lambda **kwargs: os.path.abspath("test_output_amp")

    # Run the function to sort 'amp' files
    result = tif_amp_pha_sort(typ='amp')
    
    # Verification
    print("\nVerifying results...")
    assert len(result) == 2
    assert os.path.exists("test_output_amp/scan_01_amp.tif")
    assert os.path.exists("test_output_amp/scan_02_amp.tif")
    assert not os.path.exists("test_output_amp/scan_01_pha.tif")
    print("Test passed.")

    # Cleanup
    shutil.rmtree("test_data")
    shutil.rmtree("test_output_amp")

    print("\nTest complete.")
