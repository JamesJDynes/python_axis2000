import numpy as np
import h5py
import os
from tkinter import filedialog, simpledialog, Toplevel, Label, Button, Frame
from tkinter import ttk

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

class AxisSelectionDialog:
    """A custom dialog to select X and Y axes from a list of variables."""
    def __init__(self, parent, var_list):
        self.top = Toplevel(parent)
        self.top.title("Select Axes")
        self.var_list = var_list
        self.selection = None

        Label(self.top, text="Select X-Axis:").pack(pady=5)
        self.x_combo = ttk.Combobox(self.top, values=self.var_list, state="readonly")
        self.x_combo.pack(padx=10, pady=5)
        self.x_combo.current(0)

        Label(self.top, text="Select Y-Axis:").pack(pady=5)
        self.y_combo = ttk.Combobox(self.top, values=self.var_list, state="readonly")
        self.y_combo.pack(padx=10, pady=5)
        self.y_combo.current(1 if len(self.var_list) > 1 else 0)

        btn_frame = Frame(self.top)
        btn_frame.pack(pady=10)
        Button(btn_frame, text="OK", command=self.on_ok).pack(side="left", padx=10)
        Button(btn_frame, text="Cancel", command=self.on_cancel).pack(side="left", padx=10)

    def on_ok(self):
        self.selection = (self.x_combo.get(), self.y_combo.get())
        self.top.destroy()

    def on_cancel(self):
        self.selection = None
        self.top.destroy()

    def show(self):
        self.top.wait_window()
        return self.selection

def read_coarse_goni_scan(file=None, nof=False, **kwargs):
    """
    Reads a coarse goniometer scan from a CLS SM beamline HDF5 file.
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select Coarse Goniometer Scan HDF5 file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            gonio_path = '/entry1/instrument/gonio/'
            
            var_names = ['alpha', 'beta', 'chi', 'phi', 'x', 'y', 'z']
            scan_data = {}
            
            for name in var_names:
                dataset_path = gonio_path + name
                if dataset_path in hf:
                    scan_data[name] = hf[dataset_path][:]
                else:
                    print(f"Warning: Dataset '{dataset_path}' not found.")

        if not scan_data:
            print("No valid goniometer data found in file.")
            return 0

        # --- Ask user to select X and Y axes ---
        root = Toplevel() # A temporary root for the dialog
        root.withdraw()
        dialog = AxisSelectionDialog(root, list(scan_data.keys()))
        selection = dialog.show()
        root.destroy()

        if not selection:
            print("Axis selection cancelled.")
            return 0
            
        x_axis_name, y_axis_name = selection
        x_data = scan_data[x_axis_name]
        y_data = scan_data[y_axis_name]

        # --- Create aXis Structure ---
        s = {
            't': '1d',
            'x': x_data,
            'd': y_data,
            'dn': y_data.copy(),
            'xl': x_axis_name,
            'yl': y_axis_name,
            'dl': f"{os.path.basename(file)}: {y_axis_name} vs {x_axis_name}"
        }
        
        # --- Plot the result ---
        import matplotlib.pyplot as plt
        plt.figure()
        plt.plot(s['x'], s['d'], '.-')
        plt.xlabel(s['xl'])
        plt.ylabel(s['yl'])
        plt.title(s['dl'])
        plt.grid(True)
        plt.show()
        
        return s

    except Exception as e:
        print(f"Error reading HDF5 file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_coarse_goni_scan ---")

    # Create a dummy HDF5 file
    dummy_file = "test_gonio.h5"
    with h5py.File(dummy_file, 'w') as hf:
        gonio = hf.create_group('/entry1/instrument/gonio')
        gonio.create_dataset('x', data=np.linspace(0, 10, 101))
        gonio.create_dataset('y', data=np.sin(np.linspace(0, 10, 101)))
        gonio.create_dataset('z', data=np.cos(np.linspace(0, 10, 101)))
        gonio.create_dataset('alpha', data=np.arange(101))

    # Mock file dialog and axis selection dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    
    # Mock the custom dialog to avoid GUI interaction in test
    original_dialog = AxisSelectionDialog.show
    AxisSelectionDialog.show = lambda self: ('x', 'y')

    # Run the function
    result = read_coarse_goni_scan()

    # Restore original dialog function
    AxisSelectionDialog.show = original_dialog

    if result:
        print("\nSuccessfully read goniometer scan.")
        print(f"  Plotting: {result['dl']}")
        
        # Verification
        assert result['t'] == '1d'
        assert result['xl'] == 'x'
        assert result['yl'] == 'y'
        assert len(result['d']) == 101
        assert np.allclose(result['d'], np.sin(np.linspace(0, 10, 101)))
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
