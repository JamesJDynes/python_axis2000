import tkinter as tk
from tkinter import filedialog, simpledialog
import pandas as pd
import os

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE
from ax_sgm_csv_com import AX_SGM_CSV_STATE

# --- Placeholder functions for missing modules ---
def spc_load(file=None, typ=None, xcol=None, ycol=None, skip=1):
    """A more advanced loader that could replace the pandas one if needed."""
    df = pd.read_csv(file, skiprows=skip)
    x = df.iloc[:, xcol - 1].values
    y = df.iloc[:, ycol - 1].values
    return {'t': '1d', 'x': x, 'd': y, 'dl': os.path.basename(file)}

class AxSgmCsvLoad:
    def __init__(self, root, file=None):
        self.top = tk.Toplevel(root)
        self.top.title("Read SGM spectra from *.csv files")
        self.result = None
        
        self.setup_ui()
        
        if file:
            self.load_file(file)
        else:
            self.browse_file()

    def setup_ui(self):
        main_frame = tk.Frame(self.top, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # File selection
        file_frame = tk.Frame(main_frame)
        file_frame.pack(fill='x', pady=5)
        self.file_var = tk.StringVar()
        tk.Entry(file_frame, textvariable=self.file_var, state='readonly').pack(side='left', fill='x', expand=True)
        tk.Button(file_frame, text="Browse", command=self.browse_file).pack(side='left')
        
        # Header preview
        tk.Label(main_frame, text="File Header Preview:").pack(anchor='w')
        self.header_text = tk.Text(main_frame, height=8, width=80)
        self.header_text.pack(fill='x')
        
        # Column selection
        col_frame = tk.Frame(main_frame, pady=10)
        col_frame.pack(fill='x')
        
        tk.Label(col_frame, text="Energy:").pack(side='left')
        self.energy_var = tk.StringVar()
        self.energy_menu = tk.OptionMenu(col_frame, self.energy_var, "")
        self.energy_menu.pack(side='left', padx=(0, 10))
        
        tk.Label(col_frame, text="Signal:").pack(side='left')
        self.signal_var = tk.StringVar()
        self.signal_menu = tk.OptionMenu(col_frame, self.signal_var, "")
        self.signal_menu.pack(side='left', padx=(0, 10))
        
        tk.Label(col_frame, text="I0:").pack(side='left')
        self.io_var = tk.StringVar()
        self.io_menu = tk.OptionMenu(col_frame, self.io_var, "")
        self.io_menu.pack(side='left')
        
        # Mode selection
        mode_frame = tk.Frame(main_frame)
        mode_frame.pack(fill='x', pady=5)
        tk.Label(mode_frame, text="Mode:").pack(side='left')
        self.mode_var = tk.StringVar(value='Signal')
        modes = ['Signal', 'Yield (S/Io)', 'OD ln(Io/S)']
        tk.OptionMenu(mode_frame, self.mode_var, *modes).pack(side='left')
        
        # OK and Cancel
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="OK", command=self.on_ok).pack(side='left', padx=10)
        tk.Button(btn_frame, text="Cancel", command=self.on_cancel).pack(side='left', padx=10)

    def browse_file(self):
        filepath = filedialog.askopenfilename(title="Select file", filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if filepath:
            self.load_file(filepath)

    def load_file(self, filepath):
        self.file_var.set(filepath)
        try:
            # Read header to populate dropdowns
            with open(filepath, 'r') as f:
                header_line = f.readline().strip()
                # Handle potential leading comma
                if header_line.startswith(','):
                    header_line = header_line[1:]
                col_headers = [h.strip() for h in header_line.split(',')]
                
                # Update state
                AX_SGM_CSV_STATE['col_header'] = col_headers
                
                # Update UI
                self.update_dropdown(self.energy_menu, self.energy_var, col_headers, 0)
                self.update_dropdown(self.signal_menu, self.signal_var, col_headers, 7)
                self.update_dropdown(self.io_menu, self.io_var, col_headers, 3)
                
                # Show header preview
                self.header_text.delete('1.0', 'end')
                self.header_text.insert('1.0', header_line + '\n')
                for i in range(5):
                    self.header_text.insert('end', f.readline())
                    
        except Exception as e:
            print(f"Error reading file header: {e}")

    def update_dropdown(self, menu, var, choices, default_idx):
        menu['menu'].delete(0, 'end')
        for choice in choices:
            menu['menu'].add_command(label=choice, command=tk._setit(var, choice))
        if default_idx < len(choices):
            var.set(choices[default_idx])
        elif choices:
            var.set(choices[0])

    def on_ok(self):
        filepath = self.file_var.get()
        mode = self.mode_var.get()
        
        try:
            df = pd.read_csv(filepath, skiprows=1) # Assumes 1 header row
            
            energy_col = self.energy_var.get()
            signal_col = self.signal_var.get()
            io_col = self.io_var.get()
            
            energy = df[energy_col].values
            signal = df[signal_col].values
            
            final_signal = None
            dl_suffix = signal_col
            
            if mode == 'Signal':
                final_signal = signal
            elif mode == 'Yield (S/Io)':
                io = df[io_col].values
                final_signal = np.divide(signal, io, out=np.zeros_like(signal), where=io!=0)
                dl_suffix = f"{signal_col}/{io_col}"
            elif mode == 'OD ln(Io/S)':
                io = df[io_col].values
                # Avoid log(0) or division by zero
                ratio = np.divide(io, signal, out=np.ones_like(signal), where=signal!=0)
                final_signal = np.log(np.maximum(ratio, 1e-9)) # Use maximum to avoid log(<=0)
                dl_suffix = f"ln({io_col}/{signal_col})"
                
            self.result = {
                't': '1d',
                'x': energy,
                'd': final_signal,
                'dn': final_signal.copy(),
                'dl': f"{os.path.basename(filepath)} {dl_suffix}"
            }
            
        except Exception as e:
            print(f"Failed to process file: {e}")
            self.result = None
            
        self.top.destroy()

    def on_cancel(self):
        self.result = None
        self.top.destroy()

def ax_sgm_csv_load(file=None, ext=None, group_leader=None):
    if group_leader is None:
        root = tk.Tk()
        root.withdraw()
    else:
        root = group_leader
        
    app = AxSgmCsvLoad(root, file=file)
    root.wait_window(app.top)
    
    return getattr(app, 'result', None)

if __name__ == "__main__":
    # Test harness
    print("--- Testing ax_sgm_csv_load ---")
    
    # Create a dummy CSV file
    dummy_file = "test_sgm.csv"
    with open(dummy_file, "w") as f:
        f.write("Energy,TEY,Diode,I0,SDD1,SDD2,SDD3,TFY\n")
        f.write("280,0.1,0.2,1,10,11,12,33\n")
        f.write("281,0.2,0.3,1,20,21,22,63\n")
        f.write("282,0.5,0.6,1,50,51,52,153\n")
        
    # Mock the file dialog
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    
    # Run the function
    mcf = ax_sgm_csv_load()
    
    if mcf:
        print("\nax_sgm_csv_load returned data:")
        print(mcf)
    else:
        print("\nax_sgm_csv_load was cancelled or failed.")
        
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
        
    print("\nTest complete.")
