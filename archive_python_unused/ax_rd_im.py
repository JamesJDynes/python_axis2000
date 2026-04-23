import numpy as np
import os
import glob

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

def ax_rd_im(fileheader, bin_factor=None, img_ext='im1', help_flag=False):
    """
    Reads ALS BL7 image files (*.im*) and converts them into a data structure.
    This function is designed to process one set of files at a time, e.g.,
    {90123001.dat, 90123001.im0, 90123001.im1} -> loaded into memory.
    
    Args:
        fileheader (str): The base name of the files (e.g., '90123001').
        bin_factor (int, optional): Factor for binning the image (e.g., 2 for 2x2).
        img_ext (str, optional): The specific image extension to prioritize (e.g., 'im1').
        help_flag (bool): If True, prints a help message and returns.
    """
    
    if help_flag:
        print('ax_rd_im, fileheader: READ ALS BL7 files for conversion.')
        print('  Looks for files like "fileheader.dat", "fileheader.im0", "fileheader.im1"')
        return

    # Find all files matching the header
    filelist = sorted(glob.glob(f"{fileheader}.*"))
    
    if not filelist:
        print(f'Could not find any files "{fileheader}.*"')
        return

    # Find the .dat file
    dat_file = f"{fileheader}.dat"
    if dat_file not in filelist:
        print(f'Could not find file "{dat_file}"')
        return

    # --- Read .dat file for metadata ---
    try:
        with open(dat_file, 'r') as f:
            # Line 1: x_start, x_step, n_cols
            line1 = f.readline().split()
            x_start, x_step, n_cols = [float(line1[0]), float(line1[1]), int(line1[2])]
            
            # Line 2: y_start, y_step, n_rows
            line2 = f.readline().split()
            y_start, y_step, n_rows = [float(line2[0]), float(line2[1]), int(line2[2])]
            
            # Line 3: dwell, energy
            line3 = f.readline().split()
            dwell = float(line3[2])
            energy = float(line3[3]) if len(line3) > 3 else 0.0
            
    except (IOError, IndexError, ValueError) as e:
        print(f"Error reading .dat file: {e}")
        return

    # --- Read image files (*.im*) ---
    image_files = [f for f in filelist if os.path.splitext(f)[1].startswith('.im')]
    n_data = len(image_files)
    
    if n_data == 0:
        print("No .im* files found.")
        return
        
    image_data_list = []
    im_dat_index = 0 # Index of the prioritized image extension
    
    for i, f in enumerate(image_files):
        if os.path.splitext(f)[1][1:] == img_ext:
            im_dat_index = i
            
        try:
            # Read space-separated integer data
            img = np.loadtxt(f, dtype=np.int16).reshape((n_rows, n_cols))
            image_data_list.append(img)
        except Exception as e:
            print(f"Error reading image file {f}: {e}")
            return
            
    # Stack images into a 3D array (depth, rows, cols)
    image_data = np.stack(image_data_list, axis=0)
    
    # --- Binning (optional) ---
    if bin_factor and bin_factor > 1:
        # Truncate to be divisible by bin_factor
        new_rows = (n_rows // bin_factor) * bin_factor
        new_cols = (n_cols // bin_factor) * bin_factor
        
        image_data = image_data[:, :new_rows, :new_cols]
        
        # Reshape and mean for binning
        # Shape becomes (n_data, new_rows/bin, bin, new_cols/bin, bin)
        sh = (n_data, new_rows // bin_factor, bin_factor, new_cols // bin_factor, bin_factor)
        image_data = image_data.reshape(sh).mean(-1).mean(2)
        
        n_rows, n_cols = image_data.shape[1], image_data.shape[2]

    # --- Handle negative values (rollover from unsigned int) ---
    if np.min(image_data) < 0:
        image_data = image_data.astype(np.int32)
        image_data[image_data < 0] += 65536
        
    # --- Finalize data structure ---
    # The IDL code forces a 2-slice array and puts the prioritized image in the first slice.
    if n_data == 1:
        final_data = np.zeros((2, n_rows, n_cols), dtype=image_data.dtype)
        final_data[0, :, :] = image_data[0, :, :]
        final_data[1, :, :] = 1.0 # Second slice is 1.0
    else:
        final_data = image_data.copy()
        # Swap the prioritized image to the first slice
        final_data[0, :, :], final_data[im_dat_index, :, :] = \
            final_data[im_dat_index, :, :], final_data[0, :, :].copy()
            
    # The original procedure seems to update a global state rather than returning.
    # We will simulate this by printing the results.
    print("\n--- Data Loaded ---")
    print(f"Energy: {energy} eV, Dwell: {dwell} ms")
    print(f"Final data shape (num_images, rows, cols): {final_data.shape}")
    print(f"Data from '{img_ext}' is in the first slice.")
    
    # In a real app, you would update AXIS_STATE here, e.g.:
    # AXIS_STATE['image_stack'] = final_data
    # AXIS_STATE['sd'] = {'dwell_time': dwell, 'wavelength': 1239.8 / energy}
    
if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_rd_im ---")
    
    # Create dummy files
    file_header = "test990101"
    
    # .dat file
    with open(f"{file_header}.dat", "w") as f:
        f.write("0.0 0.1 10\n") # x_start, x_step, n_cols
        f.write("0.0 0.1 10\n") # y_start, y_step, n_rows
        f.write("0 0 100 285.5\n") # delays, dwell, energy
        
    # .im0 file
    with open(f"{file_header}.im0", "w") as f:
        for i in range(10):
            f.write(" ".join(map(str, np.full(10, i * 10))) + "\n")
            
    # .im1 file
    with open(f"{file_header}.im1", "w") as f:
        for i in range(10):
            f.write(" ".join(map(str, np.full(10, 100 + i * 10))) + "\n")
            
    # Run the function
    ax_rd_im(file_header, bin_factor=2)
    
    # Cleanup
    for ext in [".dat", ".im0", ".im1"]:
        os.remove(f"{file_header}{ext}")
        
    print("\nTest complete.")
