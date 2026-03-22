import numpy as np
import os
from tkinter import filedialog, messagebox

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axis_log(message):
    print(f"LOG: {message}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def file_overwrite(group=None, val=1):
    """Placeholder for the file overwrite dialog."""
    res = messagebox.askyesnocancel("Overwrite?", "File exists. Overwrite?")
    if res is None: return 0 # Change name
    if res: return 1 # Overwrite
    return 0

def litho_save(tmp, file=None, nof=False):
    """
    Writes an image as a set of (x,y,t) triplets for all non-zero pixels.
    
    Args:
        tmp (dict): An AXIS 2d structure.
        file (str, optional): Filename to write.
        
    Returns:
        str: The filename written, or an empty string if cancelled.
    """
    
    if not isinstance(tmp, dict) or tmp.get('t') != '2d':
        print("Error: Input must be a valid 2D aXis structure.")
        return ''
        
    # --- Handle Filename and Overwriting ---
    if file:
        if os.path.exists(file):
            choice = file_overwrite()
            if choice == 0: # Change name
                file = filedialog.asksaveasfilename(
                    title='Alternate file name',
                    defaultextension=".xyt",
                    filetypes=[("XYT files", "*.xyt")]
                )
            elif choice == 2: # Overwrite all (not implemented here, treat as overwrite)
                pass
    else:
        fltr = "*.xyt"
        if nof: fltr = "*.*"
        file = filedialog.asksaveasfilename(
            title="Save Litho File As...",
            defaultextension=".xyt",
            filetypes=[("XYT files", fltr)]
        )
        
    if not file:
        return ''
        
    # Force extension
    base, _ = os.path.splitext(file)
    file = base + '.xyt'
    fileshort = os.path.basename(file)
    
    # --- Write the file ---
    try:
        with open(file, 'w') as f:
            # --- Write Header ---
            f.write('<xyt-header type="no_energy">\n')
            
            x_axis = tmp['x']
            y_axis = tmp['y']
            
            x_range = x_axis[-1] - x_axis[0]
            y_range = y_axis[-1] - y_axis[0]
            step = x_axis[1] - x_axis[0] if len(x_axis) > 1 else 0
            
            header_line = (
                f'<X-range= "{x_range:.3f}"  Y-range = "{y_range:.3f}"  '
                f'step = "{step:.5f}">\n'
            )
            f.write(header_line)
            f.write("</xyt-header>\n")
            
            # --- Write Data ---
            data = tmp['d'] # Assumes (nx, ny) shape from aXis convention
            nx, ny = data.shape
            npoints = 0
            
            # Find indices of non-zero pixels
            # This is much more efficient than nested loops
            ix, iy = np.where(data > 0)
            
            for i, j in zip(ix, iy):
                x_val = x_axis[i]
                y_val = y_axis[j]
                t_val = data[i, j]
                # Format: x, y, t, iy, ix
                f.write(f"{x_val} {y_val} {t_val} {j} {i}\n")
                npoints += 1
                
        axis_log(f'Wrote {npoints} points to litho file: {fileshort}')
        axis_log(f'Full size of image is {x_axis[-1]} by {y_axis[-1]}')
        
        return file
        
    except Exception as e:
        print(f"Error writing to {file}: {e}")
        return ''

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing litho_save ---")
    
    # Create a dummy image structure
    x = np.arange(3) * 1.0
    y = np.arange(3) * 1.0
    d = np.array([
        [0.0, 10.0, 0.0],
        [20.0, 30.0, 0.0],
        [0.0, 0.0, 40.0]
    ]).T # Transpose to match aXis (nx, ny) convention
    
    tmp_struct = {
        't': '2d',
        'x': x,
        'y': y,
        'd': d,
        'dl': 'test_litho'
    }
    
    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.xyt"
    
    # Run the function
    output_file = litho_save(tmp_struct)
    
    # Verify the output
    if output_file and os.path.exists(output_file):
        print(f"Output written to: {output_file}")
        with open(output_file, "r") as f:
            content = f.read()
            print("\nFile content:")
            print(content)
            
        # Check number of data lines (should be 4 non-zero points)
        num_data_lines = len(content.strip().split('\n')) - 3
        assert num_data_lines == 4
        
        # Check one line
        # The point (1,0) has value 10.0. iy=0, ix=1.
        assert "1.0 0.0 10.0 0 1" in content
        
        print("\nTest passed.")
        os.remove(output_file)
    else:
        print("Test failed.")
        
    print("\nTest complete.")
