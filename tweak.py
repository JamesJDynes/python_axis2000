import numpy as np
import tkinter as tk
from tkinter import messagebox

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def PlotBuf(buf_num):
    """Placeholder for plotting a buffer."""
    print(f"Refreshing plot for buffer {buf_num} with new display settings.")
    print(f"  disp_min: {AXIS_STATE.get('disp_min')}")
    print(f"  disp_max: {AXIS_STATE.get('disp_max')}")
    print(f"  disp_gamma: {AXIS_STATE.get('disp_gamma')}")

def tweak():
    """
    Creates a widget to fine-tune image display parameters (min, max, gamma).
    """
    # --- Get current data and display settings ---
    cur_buf = AXIS_STATE.get('CurBuf', 0)
    try:
        s = AXIS_STATE['Data'][cur_buf]
        if not isinstance(s, dict) or 'd' not in s:
            raise (IndexError)
    except (IndexError, TypeError):
        messagebox.showerror("Error", "No valid data in the current buffer.")
        return

    # --- GUI Setup ---
    root = tk.Tk()
    root.title("Tweak Display")

    # Initialize Tkinter variables with current state
    min_var = tk.DoubleVar(value=AXIS_STATE.get('disp_min', np.min(s['d'])))
    max_var = tk.DoubleVar(value=AXIS_STATE.get('disp_max', np.max(s['d'])))
    gamma_var = tk.DoubleVar(value=AXIS_STATE.get('disp_gamma', 1.0))

    # --- Functions ---
    def apply_changes():
        """Update global state and refresh plot."""
        AXIS_STATE['disp_min'] = min_var.get()
        AXIS_STATE['disp_max'] = max_var.get()
        AXIS_STATE['disp_gamma'] = gamma_var.get()
        PlotBuf(cur_buf)

    def auto_scale():
        """Calculate and set min/max from data."""
        d_min = np.min(s['d'])
        d_max = np.max(s['d'])
        min_var.set(d_min)
        max_var.set(d_max)
        apply_changes()

    # --- Widgets ---
    main_frame = tk.Frame(root, padx=10, pady=10)
    main_frame.pack()

    # Sliders
    # Determine a reasonable range for the sliders based on data
    data_min, data_max = np.min(s['d']), np.max(s['d'])
    
    tk.Label(main_frame, text="Min").pack()
    min_slider = tk.Scale(main_frame, from_=data_min, to=data_max, variable=min_var, orient=tk.HORIZONTAL, length=200, resolution=(data_max-data_min)/200)
    min_slider.pack()

    tk.Label(main_frame, text="Max").pack()
    max_slider = tk.Scale(main_frame, from_=data_min, to=data_max, variable=max_var, orient=tk.HORIZONTAL, length=200, resolution=(data_max-data_min)/200)
    max_slider.pack()

    tk.Label(main_frame, text="Gamma").pack()
    gamma_slider = tk.Scale(main_frame, from_=0.1, to=2.0, variable=gamma_var, orient=tk.HORIZONTAL, length=200, resolution=0.01)
    gamma_slider.pack()

    # Buttons
    button_frame = tk.Frame(main_frame)
    button_frame.pack(pady=10)
    
    apply_btn = tk.Button(button_frame, text="Apply", command=apply_changes)
    apply_btn.pack(side=tk.LEFT, padx=5)
    
    auto_btn = tk.Button(button_frame, text="Auto", command=auto_scale)
    auto_btn.pack(side=tk.LEFT, padx=5)
    
    done_btn = tk.Button(button_frame, text="Done", command=root.destroy)
    done_btn.pack(side=tk.LEFT, padx=5)

    root.mainloop()

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing tweak ---")

    # Setup a dummy state
    AXIS_STATE['CurBuf'] = 0
    AXIS_STATE['Data'] = [{
        't': '2d',
        'd': np.arange(10000).reshape(100, 100)
    }]
    AXIS_STATE['disp_min'] = 1000
    AXIS_STATE['disp_max'] = 9000
    AXIS_STATE['disp_gamma'] = 0.8

    print("Launching Tweak GUI...")
    # Run the GUI (will block until closed)
    tweak()

    print("\nGUI closed. Final state:")
    print(f"  disp_min: {AXIS_STATE.get('disp_min')}")
    print(f"  disp_max: {AXIS_STATE.get('disp_max')}")
    print(f"  disp_gamma: {AXIS_STATE.get('disp_gamma')}")

    print("\nTest complete.")
