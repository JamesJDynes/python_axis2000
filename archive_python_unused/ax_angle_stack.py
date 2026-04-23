import numpy as np
import tkinter as tk
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def ax_name(path):
    import os
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname + os.sep, filename_no_ext, ext.lstrip('.')]

def ax_sep():
    import os
    return os.sep

def axis_log(message):
    print(f"LOG: {message}")

def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def read_sdf(file, one_image=None, channel=1, region=1, map_mode=False, image_num=None, silent=False, no_interpolate=False, no_display=False, no_save=False):
    """Placeholder for reading SDF file."""
    print(f"Reading SDF file {file}")
    # Return dummy data
    # Shape: (cols, rows)
    nx, ny = 100, 100
    d = np.random.rand(nx, ny)
    x = np.arange(nx, dtype=float)
    y = np.arange(ny, dtype=float)
    
    # If reading a stack (no one_image), return 3D array
    if one_image is None and not map_mode:
        n_energies = 10
        d = np.random.rand(nx, ny, n_energies)
        
    return {'t': '2d', 'x': x, 'y': y, 'd': d, 'e': 280.0}

def stack_wb(file, data):
    """Placeholder for writing a binary stack."""
    print(f"Writing binary stack to {file}")
    print(f"Data shape: {data.shape}")

def ax_angle_stack(group=None, map_mode=False, channel=None, region=None, image_num=None, stack=False):
    """
    Processes a set of folders containing multi-images stacks for generating an angle stack.
    """
    
    axis_on = False
    if group:
        axis_on = True
        
    # Read list of folders and angles
    list_filename = pickfile2(title="List of files", filetypes=[("List files", "*.lst"), ("All files", "*.*")])
    if not list_filename: return None
    
    filename_list = []
    angle_list = []
    sl_path = ""
    
    try:
        with open(list_filename, 'r') as f:
            sl_path = f.readline().strip()
            
            for line in f:
                parts = line.strip().split(',')
                if len(parts) >= 2:
                    this_filename = parts[0].strip()
                    this_angle = float(parts[1].strip())
                    
                    # Construct full path: name + sep + name (as per IDL logic: this_name + ax_sep() + this_name)
                    # This seems to imply folder structure: folder/folder? Or folder/filename?
                    # IDL: filename_list = [this_name + ax_sep() + this_name]
                    # This suggests the list contains folder names, and inside is a file with same name?
                    # Or maybe it's just constructing a path.
                    # Let's assume standard path joining.
                    full_name = os.path.join(this_filename, this_filename)
                    filename_list.append(full_name)
                    angle_list.append(this_angle)
                    
    except Exception as e:
        print(f"Error reading list file: {e}")
        return None
        
    nfiles = len(filename_list)
    filename_ev_msec_list = [""] * nfiles
    
    t = ax_name(list_filename)
    file_short = t[1]
    axis_log(f'generating an angle-stack from {file_short}')
    
    # Define data channel
    if channel is None:
        channel = int(get_num(prompt='Data channel (1 = PMT)', val=1, group=group))
        
    # Define region
    if region is None:
        region = int(get_num(prompt='Data region', val=1, group=group))
        
    image_n = 1
    img_bgnd = 0
    img_signal = 1
    image_bs = None
    
    if map_mode:
        img_bgnd = int(get_num(prompt='image number for BACKGROUND', val=img_bgnd, group=group))
        img_signal = int(get_num(prompt='image number for SIGNAL', val=img_signal, group=group))
        image_bs = [img_bgnd, img_signal]
    else:
        if not stack:
            if image_num is None:
                image_n = int(get_num(prompt='Image number', val=1, group=group))
            else:
                image_n = int(image_num)

    # Read a single image to set up stack dimension
    # IDL: file = sl_path + filename_list(0) + '.hdr'
    # filename_list entries are like "folder/folder".
    # So path is sl_path/folder/folder.hdr
    
    import os
    file0 = os.path.join(sl_path, filename_list[0] + '.hdr')
    print(f'reading in image # {image_n} from {file0}')
    
    tmp = read_sdf(file0, one_image=image_n, channel=channel, region=region, silent=True, no_interpolate=True, no_display=True)
    
    nx = len(tmp['x'])
    ny = len(tmp['y'])
    
    image_stack = None
    ev = None
    
    if stack:
        # Read all images from each stack at each angle
        # First get dimensions of a single stack
        tmp_stack = read_sdf(file0, channel=channel, region=region, silent=True, no_interpolate=True, no_display=True, no_save=True)
        # tmp_stack['d'] should be 3D (nx, ny, n_E)
        n_E = tmp_stack['d'].shape[2]
        
        total_images = n_E * nfiles
        image_stack_all = np.zeros((nx, ny, total_images))
        filename_ev_msec_list_all = [""] * total_images
        angle_all = np.zeros(total_images)
        
        # We need 'ev' from the stack read. read_sdf returns 'e' as scalar or array?
        # Assuming we can get energy list. For now, dummy.
        ev_stack = np.linspace(280, 300, n_E) 
        
        for i in range(nfiles):
            file = os.path.join(sl_path, filename_list[i] + '.hdr')
            axis_log(f'reading in stack {filename_list[i]}')
            
            tmp_s = read_sdf(file, channel=channel, region=region, silent=True, no_interpolate=True, no_display=True, no_save=True)
            stack_data = tmp_s['d'] # (nx, ny, n_E)
            
            ibase = i * n_E
            for j in range(n_E):
                k = ibase + j
                # Generate stack axis parameter: 1000*angle + image#
                # IDL: 100*(floor(10*angle(i))+j) -> This seems to mix angle and index?
                # "e.g. angle = 2.5 ... E = 2500.0, 2501.0"
                # 2.5 * 10 = 25. floor(25) = 25. 25 + 0 = 25. 25 * 100 = 2500. Correct.
                
                angle_val = angle_list[i]
                angle_all[k] = 100 * (np.floor(10 * angle_val) + j)
                
                # filename_ev_msec_list_all(k) = ...
                # image_stack_all(*,*,k) = image_Stack(*,*,j)
                image_stack_all[:, :, k] = stack_data[:, :, j]
                
        image_stack = image_stack_all
        ev = angle_all
        
        # Write helper file
        out_file = os.path.join(t[0], t[1] + '_angle_E.lst')
        try:
            with open(out_file, 'w') as f:
                f.write(f"{list_filename}\n")
                f.write('Filename      Angle        Energy\n')
                for i in range(nfiles):
                    for j in range(n_E):
                        # Extract filename part
                        fn = os.path.basename(filename_list[i])
                        f.write(f"{fn} {angle_list[i]} {ev_stack[j]}\n")
            print(f'filenames, angles, energies stored in {out_file}')
        except Exception as e:
            print(f"Error writing helper file: {e}")

    else:
        # Read an image or map from the set of angles
        image_stack = np.zeros((nx, ny, nfiles))
        ev = np.array(angle_list)
        
        for i in range(nfiles):
            file = os.path.join(sl_path, filename_list[i] + '.hdr')
            print(f'reading in image # {image_n} from {file}')
            
            if map_mode:
                tmp = read_sdf(file, channel=channel, map_mode=True, image_num=image_bs, region=region, silent=True, no_interpolate=True)
            else:
                tmp = read_sdf(file, channel=channel, one_image=image_n, region=region, silent=True, no_interpolate=True)
                
            # tmp.e = angle(i)
            t_file = ax_name(file)
            filename_ev_msec_list[i] = f"{filename_list[i]} {angle_list[i]}"
            axis_log(f"{i}: angle: {angle_list[i]:.1f} file: {t_file[1]}")
            
            image_stack[:, :, i] = tmp['d']

    # Write stack
    filename = filedialog.asksaveasfilename(defaultextension=".ncb", filetypes=[("NCB files", "*.ncb")], title='Filename for angle stack')
    if not filename: return None
    
    stack_wb(filename, image_stack) # Pass ev and labels if needed by stack_wb
    
    return filename

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_angle_stack ---")
    
    # Mock file dialogs
    class MockFileDialog:
        def askopenfilename(self, **kwargs):
            return "test.lst"
        def asksaveasfilename(self, **kwargs):
            return "angle_stack.ncb"
            
    filedialog.askopenfilename = MockFileDialog().askopenfilename
    filedialog.asksaveasfilename = MockFileDialog().asksaveasfilename
    
    # Create dummy list file
    with open("test.lst", "w") as f:
        f.write("/path/to/data\n")
        f.write("folder1, 10.0\n")
        f.write("folder2, 20.0\n")
        
    result = ax_angle_stack()
    
    if result:
        print(f"Stack saved to {result}")
    else:
        print("Failed.")
        
    # Cleanup
    if os.path.exists("test.lst"): os.remove("test.lst")
    if os.path.exists("test_angle_E.lst"): os.remove("test_angle_E.lst")
