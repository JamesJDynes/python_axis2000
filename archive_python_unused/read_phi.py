import numpy as np
import os
from tkinter import filedialog
import io

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def read_phi(file=None, region=None, nof=False, **kwargs):
    """
    Reads a PHI ESCA data file, which can contain multiple spectral regions.
    """
    if not file:
        fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select PHI ESCA file",
            filetypes=[("All files", fltr)]
        )
    if not file:
        return 0

    try:
        with open(file, 'r') as f:
            content = f.read()
    except Exception as e:
        print(f"Error reading file {file}: {e}")
        return 0

    # Split the file content into blocks based on the "Region" delimiter
    blocks = content.split("Region,")
    
    # The first block is usually empty or a global header, so we skip it.
    if not blocks[0].strip():
        blocks = blocks[1:]

    if not blocks:
        print("No data regions found in file.")
        return 0

    all_regions_data = []

    for block in blocks:
        lines = block.strip().split('\n')
        
        # --- Parse Region Header ---
        try:
            header_parts = lines[0].split(',')
            region_num = int(header_parts[0])
            
            # If a specific region is requested, skip others
            if region is not None and region_num != region:
                continue

            # --- Read Data for this Region ---
            # Find where the actual data starts (after the header lines)
            data_start_line = 0
            for i, line in enumerate(lines):
                # Data starts after the line with column headers
                if "BE," in line or "KE," in line:
                    data_start_line = i + 1
                    break
            
            if data_start_line == 0:
                print(f"Warning: Could not find data header for Region {region_num}. Skipping.")
                continue

            # Use numpy.loadtxt on the relevant part of the block
            data_io = io.StringIO('\n'.join(lines[data_start_line:]))
            data = np.loadtxt(data_io, delimiter=',')
            
            x_axis = data[:, 0]
            y_axis = data[:, 1]

            # --- Create aXis Structure ---
            fileshort = ax_name(file)[1]
            s = {
                't': '1d',
                'x': x_axis,
                'd': y_axis,
                'dn': y_axis.copy(),
                'xl': 'Binding Energy (eV)',
                'yl': 'Counts',
                'dl': f"{fileshort} - Region {region_num}"
            }
            all_regions_data.append(s)

        except (ValueError, IndexError, Exception) as e:
            print(f"Warning: Could not parse a region block. Error: {e}")
            continue

    # --- Return Result ---
    if not all_regions_data:
        print("No matching regions found or parsed.")
        return 0
    elif len(all_regions_data) == 1:
        # If only one region was requested or found, return it directly
        return all_regions_data[0]
    else:
        # If multiple regions were read, return a list of structures
        return all_regions_data


if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_phi ---")

    # Create a dummy PHI data file with two regions
    dummy_file = "test_phi.dat"
    with open(dummy_file, "w") as f:
        f.write("Some global header info\n")
        f.write("Region,1,Survey,...\n")
        f.write("BE,Counts\n")
        f.write("1000,10\n")
        f.write("900,20\n")
        f.write("Region,2,C1s,...\n")
        f.write("BE,Counts\n")
        f.write("290,500\n")
        f.write("285,1000\n")
        f.write("280,400\n")

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # --- Test 1: Read a single specified region ---
    print("\n1. Reading Region 2...")
    result_single = read_phi(region=2)
    if result_single:
        assert result_single['t'] == '1d'
        assert len(result_single['d']) == 3
        assert np.isclose(result_single['x'][1], 285)
        assert result_single['d'][1] == 1000
        print("  Test 1 passed.")

    # --- Test 2: Read all regions ---
    print("\n2. Reading all regions...")
    result_all = read_phi()
    if result_all and isinstance(result_all, list):
        assert len(result_all) == 2
        assert "Region 1" in result_all[0]['dl']
        assert "Region 2" in result_all[1]['dl']
        assert len(result_all[0]['d']) == 2
        assert len(result_all[1]['d']) == 3
        print("  Test 2 passed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
