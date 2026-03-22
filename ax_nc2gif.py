import numpy as np
from PIL import Image
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def read_bnl(file):
    """Placeholder for reading BNL/NetCDF file."""
    print(f"Reading BNL file: {file}")
    # Return dummy data
    nx, ny = 100, 100
    sd = {'wavelength': 4.3} # Dummy wavelength for energy calculation
    return {'t': '2d', 'x': np.arange(nx), 'y': np.arange(ny), 'd': np.random.rand(nx, ny)}, sd

def ax_nc2gif():
    """
    Converts one or a series of NetCDF image files into GIF format.
    """
    
    # Prompt for first and last files of the sequence
    file1 = pickfile2(title='pick first file of sequence', filetypes=[("NetCDF files", "*.nc"), ("All files", "*.*")])
    if not file1:
        return
        
    file2 = pickfile2(title='pick last file of sequence', filetypes=[("NetCDF files", "*.nc"), ("All files", "*.*")])
    if not file2:
        return

    # Parse filenames to get root and sequence numbers
    # The IDL code assumes a specific format like DDMMM###.nc
    # Let's make a more general parser that looks for numbers at the end of the filename.
    
    try:
        dir_path = os.path.dirname(file1)
        
        base1, ext1 = os.path.splitext(os.path.basename(file1))
        base2, _ = os.path.splitext(os.path.basename(file2))
        
        # Find the numeric part
        num_str1 = ''.join(filter(str.isdigit, base1))
        num_str2 = ''.join(filter(str.isdigit, base2))
        
        # Find the non-numeric part (root)
        fileroot = base1.rstrip('0123456789')
        
        first = int(num_str1)
        last = int(num_str2)
        
        if first > last:
            first, last = last, first
            
    except (ValueError, IndexError) as e:
        print(f"Could not parse filenames. Assumes format like 'name###.nc'. Error: {e}")
        return

    # Read all images into a stack
    all_images = []
    max_vals = []
    energies = []
    
    # Read first image to get dimensions
    tmp, sd = read_bnl(file1)
    nx, ny = len(tmp['x']), len(tmp['y'])
    
    all_images.append(tmp['d'])
    max_vals.append(np.max(tmp['d']))
    energies.append(1239.8 / sd.get('wavelength', 1.0)) # Use 1.0 as fallback
    
    print(f"Processing sequence from {first} to {last}...")
    
    for i in range(first + 1, last + 1):
        # Reconstruct filename
        # This assumes the number of digits is constant
        num_digits = len(num_str1)
        file_in = os.path.join(dir_path, f"{fileroot}{str(i).zfill(num_digits)}{ext1}")
        
        if os.path.exists(file_in):
            tmp, sd = read_bnl(file_in)
            all_images.append(tmp['d'])
            max_vals.append(np.max(tmp['d']))
            energies.append(1239.8 / sd.get('wavelength', 1.0))
        else:
            print(f"Warning: File not found, skipping: {file_in}")
            # Pad with empty data to keep indices consistent? Or just skip?
            # IDL code would likely fail. Let's just skip.
            
    if not all_images:
        print("No images were loaded.")
        return

    # Convert to numpy array stack
    image_stack = np.stack(all_images, axis=-1) # Shape (nx, ny, n_images)
    max_val_all = np.max(max_vals)
    
    # Write GIF files
    for i in range(image_stack.shape[2]):
        # Reconstruct output filename
        num_digits = len(num_str1)
        current_num = first + i
        file_out = os.path.join(dir_path, f"{fileroot}{str(current_num).zfill(num_digits)}.gif")
        
        # Scale image
        # IDL: bytscl(all(*,*,i), top=topval)
        # bytscl scales data into byte range [0, top]
        
        topval = 255 * max_vals[i] / max_val_all
        
        img_slice = image_stack[:, :, i]
        
        # Normalize to [0, 1]
        slice_min = np.min(img_slice)
        slice_max = np.max(img_slice)
        
        if slice_max > slice_min:
            norm_slice = (img_slice - slice_min) / (slice_max - slice_min)
        else:
            norm_slice = np.zeros_like(img_slice)
            
        # Scale to [0, topval] and convert to byte
        byte_slice = (norm_slice * topval).astype(np.uint8)
        
        # Save as GIF
        try:
            # Data is (cols, rows), PIL needs (width, height) which is (cols, rows)
            # But numpy arrays are often indexed (rows, cols).
            # Let's assume our read_bnl returns (cols, rows) as per IDL.
            # If it's (rows, cols), we need to transpose.
            # Let's assume read_bnl returns (nx, ny) which is (cols, rows)
            
            # PIL Image.fromarray expects (height, width) for 2D array
            # So we need to transpose our (cols, rows) data.
            img_to_save = Image.fromarray(byte_slice.T, 'L')
            img_to_save.save(file_out)
            
            print(f"Wrote GIF file: {file_out}")
            
        except Exception as e:
            print(f"Error writing GIF {file_out}: {e}")

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_nc2gif ---")
    
    # This function is highly interactive and depends on a specific file naming scheme.
    # A full automated test is complex. Running it will open dialogs.
    
    # Mocking dialogs for a test run
    class MockDialog:
        def __init__(self):
            self.files = ["test_data/img001.nc", "test_data/img003.nc"]
        def askopenfilename(self, **kwargs):
            return self.files.pop(0)
            
    filedialog.askopenfilename = MockDialog().askopenfilename
    
    # Create dummy files
    os.makedirs("test_data", exist_ok=True)
    for i in range(1, 4):
        with open(f"test_data/img{str(i).zfill(3)}.nc", "w") as f:
            f.write("dummy nc file")
            
    ax_nc2gif()
    
    # Cleanup
    import shutil
    if os.path.exists("test_data"):
        shutil.rmtree("test_data")
        
    print("\nTest complete.")
