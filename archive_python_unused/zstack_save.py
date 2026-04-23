import numpy as np
import tkinter as tk
from tkinter import simpledialog, filedialog, messagebox

# Placeholder for common blocks or global state
try:
    from zstack_common import ZSTACK_STATE
    from axis_com import AXIS_STATE
except ImportError:
    ZSTACK_STATE = {}
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Called stack_wb() to save stack to {filename}")

def spc_save(s, file=None):
    """Placeholder for saving a spectrum."""
    print(f"Called spc_save() to save spectrum to {file}")

def zstack_save_mapper(filename, indices, shifts, params):
    """Placeholder for saving shift data."""
    print(f"Called zstack_save_mapper() to save shifts to {filename}")

def zstack_save():
    """
    Saves Z-stack data (stack, spectrum, or shifts) by dispatching to the
    appropriate writer.
    """
    # --- Get User Choice for Format ---
    root = tk.Tk()
    root.withdraw()

    options = [
        "Z-stack (*.ncb)",
        "Through-focus spectrum (*.dat)",
        "Alignment shifts (*.map)"
    ]
    prompt = "Select data to save:\n\n" + "\n".join(f"{i+1}. {name}" for i, name in enumerate(options))

    choice = simpledialog.askinteger("Select Data to Save", prompt, parent=root, minvalue=1, maxvalue=len(options))

    if choice is None:
        print("Save cancelled.")
        return

    # --- Get Filename and Dispatch ---
    defpath = AXIS_STATE.get('DefPath', '')
    
    if choice == 1: # Save Z-stack
        if ZSTACK_STATE.get('image_stack') is None:
            messagebox.showerror("Error", "No Z-stack data to save.")
            return
        file = filedialog.asksaveasfilename(title="Save Z-Stack", initialdir=defpath, defaultextension=".ncb")
        if file:
            # stack_wb uses global state, so we need to make sure it's populated
            # from ZSTACK_STATE if they are different.
            # For this conversion, we assume the relevant state is already in AXIS_STATE
            # or that stack_wb is adapted to use ZSTACK_STATE.
            # Let's explicitly copy it for clarity.
            AXIS_STATE['image_stack'] = ZSTACK_STATE.get('image_stack')
            AXIS_STATE['ev'] = ZSTACK_STATE.get('z_axis')
            # ... and other necessary params like n_cols, x_start etc.
            stack_wb(file)
            
    elif choice == 2: # Save Spectrum
        spectrum = ZSTACK_STATE.get('spectrum')
        if spectrum is None:
            messagebox.showerror("Error", "No spectrum data to save.")
            return
        file = filedialog.asksaveasfilename(title="Save Spectrum", initialdir=defpath, defaultextension=".dat")
        if file:
            s_to_save = {
                't': '1d',
                'x': ZSTACK_STATE.get('z_axis'),
                'd': spectrum,
                'dl': 'Through-focus spectrum'
            }
            spc_save(s_to_save, file=file)
            
    elif choice == 3: # Save Shifts
        x_shift = ZSTACK_STATE.get('x_shift')
        y_shift = ZSTACK_STATE.get('y_shift')
        if x_shift is None or y_shift is None:
            messagebox.showerror("Error", "No alignment shifts to save.")
            return
        file = filedialog.asksaveasfilename(title="Save Shifts", initialdir=defpath, defaultextension=".map")
        if file:
            indices = np.arange(len(x_shift))
            shifts = np.vstack([x_shift, y_shift])
            params = "Z-stack alignment shifts"
            zstack_save_mapper(file, indices, shifts, params)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing zstack_save ---")

    # Setup dummy state
    ZSTACK_STATE['image_stack'] = np.random.rand(10, 10, 5)
    ZSTACK_STATE['z_axis'] = np.arange(5)
    ZSTACK_STATE['spectrum'] = np.random.rand(5)
    ZSTACK_STATE['x_shift'] = np.random.rand(5)
    ZSTACK_STATE['y_shift'] = np.random.rand(5)

    # Mock user dialogs to test path 1 (Save Z-stack)
    simpledialog.askinteger = lambda *args, **kwargs: 1
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.ncb"

    # Run the dispatcher
    zstack_save()

    # Verification is done by checking the print output from the mock functions.
    print("\nTest complete. Check console for 'Called stack_wb...' message.")
