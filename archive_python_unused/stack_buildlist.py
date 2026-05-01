import tkinter as tk
from tkinter import filedialog, messagebox
import os
import glob

# Placeholder for common blocks or global state
# In a real application, these would be imported from a config module
STACK_BLDLST_STATE = {
    'pick_directory': '',
    'pick_filelist': [],
    'stack_filelist': [],
    'stack_evlist': [],
    'stack_file_ev_msec_list': [],
    'this_filename': '',
    'first_filename': '',
    'last_filename': '',
    'list_filename': '',
    'got_first': False,
    'got_last': False,
    'got_a_file': False,
    'got_list_filename': False,
    'this_ev': 0.0,
    'first_ev': 0.0,
    'last_ev': 0.0
}

# --- Placeholder functions for missing modules ---
def read_stxm(filename, header_only=False, nocopybytes=False):
    """Placeholder for reading STXM file."""
    print(f"Reading STXM file {filename}")
    # Return dummy data
    sd = {'wavelength': 1239.852, 'dwell_time': 1.0}
    n_cols = 100
    n_rows = 100
    return sd, n_cols, n_rows

def stack_writelist(filename, filelist):
    """Placeholder for writing stack list."""
    print(f"Writing stack list to {filename}")
    try:
        with open(filename, 'w') as f:
            for item in filelist:
                f.write(f"{item}\n")
    except Exception as e:
        print(f"Error writing list file: {e}")

def stack_bldlst_header_num(filename):
    """
    Parses a filename to extract the header, number, and trailer.
    Assumes filename format like 'prefix123suffix.ext'.
    """
    base = os.path.basename(filename)
    name, ext = os.path.splitext(base)
    
    # Find the numeric part at the end of the name
    num_str = ''
    for char in reversed(name):
        if char.isdigit():
            num_str = char + num_str
        else:
            break
            
    if not num_str:
        return '', '', ''
        
    header = name[:-len(num_str)]
    trailer = ext
    
    # In IDL code, trailer included everything after the number.
    # Here we assume standard extension.
    # If the number is in the middle, this logic needs to be more complex.
    # The IDL code searches backwards from the dot.
    
    return header, num_str, trailer

def stack_bldlst_doit():
    """
    Generates the list of files between first and last.
    """
    first = STACK_BLDLST_STATE['first_filename']
    last = STACK_BLDLST_STATE['last_filename']
    
    if not first or not last:
        return

    dir_path = os.path.dirname(first)
    
    header, first_num_str, trailer = stack_bldlst_header_num(first)
    _, last_num_str, _ = stack_bldlst_header_num(last)
    
    if not first_num_str or not last_num_str:
        print("Could not parse file numbers.")
        return

    start_num = int(first_num_str)
    end_num = int(last_num_str)
    num_len = len(first_num_str)
    
    file_list = []
    ev_list = []
    desc_list = []
    
    for i in range(start_num, end_num + 1):
        # Format number with leading zeros
        num_str = str(i).zfill(num_len)
        filename = f"{header}{num_str}{trailer}"
        full_path = os.path.join(dir_path, filename)
        
        if os.path.exists(full_path):
            sd, n_cols, n_rows = read_stxm(full_path, header_only=True)
            ev = 12398.52 / sd['wavelength']
            desc = f"{filename} {ev:.2f} eV {sd['dwell_time']} msec {n_cols}x{n_rows}"
            
            file_list.append(full_path)
            ev_list.append(ev)
            desc_list.append(desc)
            
    # Sort by energy
    sorted_indices = sorted(range(len(ev_list)), key=lambda k: ev_list[k])
    
    STACK_BLDLST_STATE['stack_filelist'] = [file_list[i] for i in sorted_indices]
    STACK_BLDLST_STATE['stack_evlist'] = [ev_list[i] for i in sorted_indices]
    STACK_BLDLST_STATE['stack_file_ev_msec_list'] = [desc_list[i] for i in sorted_indices]

class StackBuildList:
    def __init__(self, root):
        self.root = root
        self.top = tk.Toplevel(root)
        self.top.title("Stack Build List")
        
        self.setup_ui()
        
    def setup_ui(self):
        main_frame = tk.Frame(self.top)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        col1 = tk.Frame(main_frame, padx=5, pady=5)
        col1.pack(side=tk.LEFT, fill=tk.Y)
        
        col2 = tk.Frame(main_frame, padx=5, pady=5)
        col2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Directory Selection
        dir_frame = tk.LabelFrame(col1, text="Directory")
        dir_frame.pack(fill=tk.X, pady=5)
        
        self.dir_var = tk.StringVar()
        tk.Entry(dir_frame, textvariable=self.dir_var).pack(fill=tk.X)
        tk.Button(dir_frame, text="Browse", command=self.browse_directory).pack()
        
        # File List
        self.file_listbox = tk.Listbox(dir_frame, height=6)
        self.file_listbox.pack(fill=tk.X)
        self.file_listbox.bind('<<ListboxSelect>>', self.on_file_select)
        
        # Current File Info
        info_frame = tk.LabelFrame(col1, text="Current File")
        info_frame.pack(fill=tk.X, pady=5)
        self.curr_file_lbl = tk.Label(info_frame, text="")
        self.curr_file_lbl.pack()
        self.curr_dims_lbl = tk.Label(info_frame, text="")
        self.curr_dims_lbl.pack()
        self.curr_ev_lbl = tk.Label(info_frame, text="")
        self.curr_ev_lbl.pack()
        
        # First/Last Selection
        sel_frame = tk.LabelFrame(col1, text="Range Selection")
        sel_frame.pack(fill=tk.X, pady=5)
        
        tk.Button(sel_frame, text="Set as First", command=self.set_first).pack(fill=tk.X)
        self.first_lbl = tk.Label(sel_frame, text="First: None")
        self.first_lbl.pack()
        
        tk.Button(sel_frame, text="Set as Last", command=self.set_last).pack(fill=tk.X)
        self.last_lbl = tk.Label(sel_frame, text="Last: None")
        self.last_lbl.pack()
        
        self.add_btn = tk.Button(sel_frame, text="Add First -> Last to List", command=self.add_range, state=tk.DISABLED)
        self.add_btn.pack(fill=tk.X, pady=5)
        
        # Save List
        save_frame = tk.LabelFrame(col1, text="Save List")
        save_frame.pack(fill=tk.X, pady=5)
        
        self.save_name_var = tk.StringVar()
        tk.Entry(save_frame, textvariable=self.save_name_var).pack(fill=tk.X)
        self.save_btn = tk.Button(save_frame, text="Save List", command=self.save_list, state=tk.DISABLED)
        self.save_btn.pack(fill=tk.X)
        
        tk.Button(col1, text="Reset List", command=self.reset_list).pack(fill=tk.X, pady=5)
        tk.Button(col1, text="List Complete!", command=self.top.destroy).pack(fill=tk.X)
        
        # Stack List Display
        tk.Label(col2, text="Stack File List").pack()
        self.stack_listbox = tk.Text(col2, width=50, height=20)
        self.stack_listbox.pack(fill=tk.BOTH, expand=True)

    def browse_directory(self):
        d = filedialog.askdirectory()
        if d:
            self.dir_var.set(d)
            STACK_BLDLST_STATE['pick_directory'] = d
            self.update_file_list()

    def update_file_list(self):
        d = self.dir_var.get()
        if not d: return
        
        files = glob.glob(os.path.join(d, "*.nc"))
        self.file_listbox.delete(0, tk.END)
        
        if not files:
            self.file_listbox.insert(tk.END, "No files")
            STACK_BLDLST_STATE['pick_filelist'] = []
        else:
            # Sort files? IDL findfile order is system dependent.
            files.sort()
            STACK_BLDLST_STATE['pick_filelist'] = files
            for f in files:
                self.file_listbox.insert(tk.END, os.path.basename(f))

    def on_file_select(self, event):
        selection = self.file_listbox.curselection()
        if not selection: return
        
        idx = selection[0]
        files = STACK_BLDLST_STATE['pick_filelist']
        if not files: return
        
        filename = files[idx]
        STACK_BLDLST_STATE['this_filename'] = filename
        
        sd, n_cols, n_rows = read_stxm(filename, header_only=True)
        
        if n_cols != 0:
            ev = 12398.52 / sd['wavelength']
            STACK_BLDLST_STATE['this_ev'] = ev
            STACK_BLDLST_STATE['got_a_file'] = True
            
            self.curr_file_lbl.config(text=os.path.basename(filename))
            self.curr_dims_lbl.config(text=f"{n_cols} x {n_rows}")
            self.curr_ev_lbl.config(text=f"{ev:.2f} eV")
        else:
            STACK_BLDLST_STATE['got_a_file'] = False

    def set_first(self):
        if STACK_BLDLST_STATE['got_a_file']:
            STACK_BLDLST_STATE['first_filename'] = STACK_BLDLST_STATE['this_filename']
            STACK_BLDLST_STATE['first_ev'] = STACK_BLDLST_STATE['this_ev']
            STACK_BLDLST_STATE['got_first'] = True
            
            self.first_lbl.config(text=f"First: {os.path.basename(STACK_BLDLST_STATE['first_filename'])}")
            self.check_range_ready()

    def set_last(self):
        if STACK_BLDLST_STATE['got_a_file']:
            STACK_BLDLST_STATE['last_filename'] = STACK_BLDLST_STATE['this_filename']
            STACK_BLDLST_STATE['last_ev'] = STACK_BLDLST_STATE['this_ev']
            STACK_BLDLST_STATE['got_last'] = True
            
            self.last_lbl.config(text=f"Last: {os.path.basename(STACK_BLDLST_STATE['last_filename'])}")
            self.check_range_ready()

    def check_range_ready(self):
        if STACK_BLDLST_STATE['got_first'] and STACK_BLDLST_STATE['got_last']:
            self.add_btn.config(state=tk.NORMAL)
        else:
            self.add_btn.config(state=tk.DISABLED)

    def add_range(self):
        stack_bldlst_doit()
        self.update_stack_display()
        
        # Reset selection
        STACK_BLDLST_STATE['got_first'] = False
        STACK_BLDLST_STATE['got_last'] = False
        self.first_lbl.config(text="First: None")
        self.last_lbl.config(text="Last: None")
        self.add_btn.config(state=tk.DISABLED)
        
        if len(STACK_BLDLST_STATE['stack_filelist']) > 0:
            self.save_btn.config(state=tk.NORMAL)

    def update_stack_display(self):
        self.stack_listbox.delete('1.0', tk.END)
        for item in STACK_BLDLST_STATE['stack_file_ev_msec_list']:
            self.stack_listbox.insert(tk.END, item + "\n")

    def reset_list(self):
        STACK_BLDLST_STATE['stack_filelist'] = []
        STACK_BLDLST_STATE['stack_evlist'] = []
        STACK_BLDLST_STATE['stack_file_ev_msec_list'] = []
        self.update_stack_display()
        self.save_btn.config(state=tk.DISABLED)

    def save_list(self):
        filename = self.save_name_var.get()
        if not filename: return
        
        if not filename.lower().endswith('.sl'):
            filename += '.sl'
            
        stack_writelist(filename, STACK_BLDLST_STATE['stack_filelist'])
        STACK_BLDLST_STATE['list_filename'] = filename

def stack_buildlist():
    root = tk.Tk()
    root.withdraw()
    app = StackBuildList(root)
    root.mainloop()
    
    return STACK_BLDLST_STATE['list_filename'], STACK_BLDLST_STATE['stack_filelist']

if __name__ == "__main__":
    # Test harness
    print("--- Testing stack_buildlist ---")
    print("Run stack_buildlist() to start the GUI.")
    # stack_buildlist()
