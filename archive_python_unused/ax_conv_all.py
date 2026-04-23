import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def ax_name(path):
    import os
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext]

def read_all(file=None, pipico=False, axis_on=False, energy=None, silent=False):
    """Placeholder for reading a single *.all file."""
    print(f"Reading ALL file: {file}")
    # Return dummy data
    nx, ny = 100, 100
    return {'t': '2d', 'x': np.arange(nx), 'y': np.arange(ny), 'd': np.random.rand(nx, ny)}

def stack_wb(file, data, ev, labels):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to {file}")
    print(f"Data shape: {data.shape}")

def splot(s):
    print("Plotting spectrum...")

def PlotBuf(buf_num):
    print(f"Plotting buffer {buf_num}")

def HANDLE_VALUE(handle, value, set_val=False):
    if set_val:
        AXIS_STATE['Data'][handle] = value

def ax_conv_all(axis_on=False):
    """
    Converts a sequence of ALL correlated time-of-flight files to axis binary file format.
    """
    
    # Get first and last files
    file1 = pickfile2(title='pick first file of sequence', filetypes=[("ALL files", "*a.*"), ("All files", "*.*")])
    if not file1: return 0
    
    file2 = pickfile2(title='pick last file of sequence', filetypes=[("ALL files", "*a.*"), ("All files", "*.*")])
    if not file2: return 0
    
    # Parse filenames
    t1 = ax_name(file1)
    fileroot = os.path.join(t1[0], t1[1])
    fileshort = t1[1]
    first = int(t1[2])
    
    t2 = ax_name(file2)
    last = int(t2[2])
    
    print('AX_CONV_ALL: converting ALL correlated event file sequence')
    print(f'    {fileroot}, {fileshort}   from {first} to {last}')
    
    # Read energies & Io file
    efile = pickfile2(title='pick energy & Io file', filetypes=[("TY files", "*.ty"), ("All files", "*.*")])
    if not efile: return 0
    
    dwell = 0.0
    energy = []
    io = []
    
    try:
        with open(efile, 'r') as f:
            # Parse header
            for line in f:
                if 'dwell' in line:
                    parts = line.split('dwell')
                    if len(parts) > 1:
                        num_str = parts[1].strip().split()[0]
                        dwell = float(num_str) / 1000.0 # usec to sec
                        print(f'dwell (s) = {dwell}')
                if 'energies' in line:
                    break # Data starts after this line
            
            # Skip data header
            f.readline()
            
            # Read data
            for line in f:
                parts = line.split()
                if len(parts) >= 2:
                    energy.append(float(parts[0]))
                    io.append(float(parts[1]))
                    
    except Exception as e:
        print(f"Error reading energy file: {e}")
        return 0
        
    energy = np.array(energy)
    io = np.array(io)
    
    # Plot Io spectrum?
    if messagebox.askyesno("Question", "Plot Io spectrum?"):
        tmp = {'t': '1d', 'x': energy, 'xl': 'E (eV)', 'd': io, 'dn': io, 'dl': f'Io from {fileshort}'}
        if axis_on:
            cur_buf = AXIS_STATE.get('CurBuf', 1)
            HANDLE_VALUE(cur_buf, tmp, set_val=True)
            PlotBuf(cur_buf)
            AXIS_STATE['CurBuf'] = (cur_buf + 1) % 10
        else:
            splot(tmp)
            
    norm_io = messagebox.askyesno("Question", "Normalize to Io spectrum?")
    
    # Read first file to get dimensions
    tmp = read_all(file=file1, pipico=True, axis_on=axis_on, energy=energy[0])
    nx = len(tmp['x'])
    ny = len(tmp['y'])
    npts = last - first + 1
    
    image_stack = np.zeros((nx, ny, npts))
    filename_ev_msec_list = [""] * npts
    
    # Read sequence and construct stack
    for i, i_file_num in enumerate(range(first, last + 1)):
        # Construct filename
        num_str = str(i_file_num).zfill(len(t1[2])) # Pad with zeros
        file = f"{fileroot}.{num_str}"
        
        tmp = read_all(file=file, axis_on=axis_on, silent=True)
        
        img_data = tmp['d']
        if norm_io:
            img_data = img_data / io[i_file_num - 1]
            
        image_stack[:, :, i] = img_data
        
        filename_ev_msec_list[i] = f"{num_str} {energy[i_file_num - 1]:.2f}  {dwell*1000:.0f}"
        
        print(f'Read_All: E = {energy[i_file_num - 1]:.2f} eV.  {file}')
        
    # Write stack
    filename = f"{fileroot}.ncb"
    filename = filedialog.asksaveasfilename(defaultextension=".ncb", initialfile=filename)
    
    if not filename: return 0
    
    ev = energy[first-1 : last]
    
    # Sort by energy if needed
    if ev[-1] < ev[0]:
        if messagebox.askyesno("Question", "Energies out of order. Sort?"):
            sort_idx = np.argsort(ev)
            ev = ev[sort_idx]
            image_stack = image_stack[:, :, sort_idx]
            filename_ev_msec_list = [filename_ev_msec_list[i] for i in sort_idx]
            
    stack_wb(filename, image_stack, ev, filename_ev_msec_list)
    
    t = ax_name(filename)
    text = f'Sequence of ALL files => stack {t[1]}'
    print(text)
    
    return filename

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_conv_all ---")
    # This function is highly interactive and depends on specific file formats.
    # A full automated test is complex. Running it will open dialogs.
    
    # Mocking dialogs for a test run
    class MockDialog:
        def __init__(self):
            self.files = ["test.a.001", "test.a.002", "test_energy.ty"]
            self.save_file = "test_stack.ncb"
        def askopenfilename(self, **kwargs):
            return self.files.pop(0)
        def asksaveasfilename(self, **kwargs):
            return self.save_file
            
    mock_dialog = MockDialog()
    filedialog.askopenfilename = mock_dialog.askopenfilename
    filedialog.asksaveasfilename = mock_dialog.asksaveasfilename
    messagebox.askyesno = lambda *args, **kwargs: False
    
    # Create dummy files
    with open("test_energy.ty", "w") as f:
        f.write("dwell 1000\n")
        f.write("energies = 2\n")
        f.write("E Io\n")
        f.write("280.0 100.0\n")
        f.write("285.0 110.0\n")
        
    with open("test.a.001", "wb") as f: pass
    with open("test.a.002", "wb") as f: pass
    
    ax_conv_all()
    
    # Cleanup
    for f in ["test.a.001", "test.a.002", "test_energy.ty", "test_stack.ncb"]:
        if os.path.exists(f): os.remove(f)
        
    print("\nTest complete.")
