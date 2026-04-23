import tkinter as tk
from tkinter import simpledialog, filedialog, messagebox

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def sav_aa(s, file=None):
    """Placeholder for saving in AXIS ASCII format."""
    print(f"Called sav_aa() to save to {file}")

def write_cts(filename, x, y):
    """Placeholder for saving in counts format."""
    print(f"Called write_cts() to save to {filename}")

def spc_save(s, file=None):
    """Placeholder for saving in SPC format."""
    print(f"Called spc_save() to save to {file}")

def write_xas():
    """
    Saves a 1D spectrum to various ASCII formats by dispatching to the
    appropriate writer. (Functionally identical to write_spectrum).
    """
    # Get the current data from the global state
    cur_buf = AXIS_STATE.get('CurBuf', 0)
    try:
        s = AXIS_STATE['Data'][cur_buf]
        if not isinstance(s, dict) or s.get('t') != '1d':
            raise IndexError
    except (IndexError, TypeError, KeyError):
        messagebox.showerror("Error", "No valid 1D spectrum in the current buffer.")
        return

    # --- Get User Choice for Format ---
    root = tk.Tk()
    root.withdraw()

    options = [
        "AXIS ASCII (*.dat)",
        "Counts (*.txt)",
        "SPC format (*.spc)"
    ]
    prompt = "Select output format:\n\n" + "\n".join(f"{i+1}. {name}" for i, name in enumerate(options))

    choice = simpledialog.askinteger("Select Format", prompt, parent=root, minvalue=1, maxvalue=len(options))

    if choice is None:
        print("Save cancelled.")
        return

    # --- Get Filename and Dispatch ---
    defpath = AXIS_STATE.get('DefPath', '')
    
    if choice == 1:
        file = filedialog.asksaveasfilename(title="Save AXIS ASCII", initialdir=defpath, defaultextension=".dat")
        if file: sav_aa(s, file=file)
    elif choice == 2:
        file = filedialog.asksaveasfilename(title="Save Counts File", initialdir=defpath, defaultextension=".txt")
        if file: write_cts(file, s['x'], s['d'])
    elif choice == 3:
        file = filedialog.asksaveasfilename(title="Save SPC File", initialdir=defpath, defaultextension=".spc")
        if file: spc_save(s, file=file)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing write_xas ---")

    # Setup dummy state
    AXIS_STATE['CurBuf'] = 0
    AXIS_STATE['Data'] = [{
        't': '1d',
        'x': [1, 2, 3],
        'd': [10, 20, 30]
    }]

    # Mock user dialogs
    simpledialog.askinteger = lambda *args, **kwargs: 1 # Choose option 1
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.dat"

    # Run the dispatcher
    write_xas()

    # Verification is done by checking the print output from the mock functions.
    print("\nTest complete. Check console for 'Called sav_aa...' message.")
