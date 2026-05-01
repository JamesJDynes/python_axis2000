import numpy as np
import tkinter as tk
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from scipy.ndimage import shift

# Placeholder for common blocks or global state
try:
    from zstack_common import ZSTACK_STATE
except ImportError:
    ZSTACK_STATE = {}

def zstack_tune():
    """
    GUI for fine-tuning the alignment of a Z-stack.
    """
    # --- Get Data from Global State ---
    image_stack = ZSTACK_STATE.get('image_stack')
    x_shift_orig = ZSTACK_STATE.get('x_shift', np.zeros(image_stack.shape[2] if image_stack is not None else 0))
    y_shift_orig = ZSTACK_STATE.get('y_shift', np.zeros(image_stack.shape[2] if image_stack is not None else 0))

    if image_stack is None:
        messagebox.showerror("Error", "No valid 3D image stack found in ZSTACK_STATE.")
        return

    nz = image_stack.shape[2]
    
    # --- Local State for Tuning ---
    state = {
        'x_shift': x_shift_orig.copy(),
        'y_shift': y_shift_orig.copy(),
        'current_img_idx': 0,
        'ref_img_idx': nz // 2
    }

    # --- GUI Setup ---
    root = tk.Tk()
    root.title("Z-Stack Alignment Tuning")

    # --- Main Frames ---
    top_frame = tk.Frame(root)
    top_frame.pack(fill=tk.BOTH, expand=True)
    control_frame = tk.Frame(root)
    control_frame.pack(fill=tk.X, padx=5, pady=5)

    # --- Matplotlib Figures ---
    fig = plt.figure(figsize=(10, 5))
    gs = fig.add_gridspec(1, 2)
    ax_shifts = fig.add_subplot(gs[0, 0])
    ax_diff = fig.add_subplot(gs[0, 1])
    canvas = FigureCanvasTkAgg(fig, master=top_frame)
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def update_displays(*args):
        """Update both plots based on current state."""
        # Get current slider values
        current_idx = state['current_img_idx']
        state['x_shift'][current_idx] = x_slider_var.get()
        state['y_shift'][current_idx] = y_slider_var.get()

        # Update shift plot
        ax_shifts.clear()
        ax_shifts.plot(state['x_shift'], 'r-o', label='X Shift')
        ax_shifts.plot(state['y_shift'], 'b-s', label='Y Shift')
        ax_shifts.axvline(current_idx, color='k', linestyle=':')
        ax_shifts.legend()
        ax_shifts.grid(True)
        ax_shifts.set_title("Shift Profiles")

        # Update difference image
        ref_img = image_stack[:, :, state['ref_img_idx']]
        current_img_orig = image_stack[:, :, current_idx]
        
        # Apply temporary shift to current image
        temp_shift_vec = (state['x_shift'][current_idx], state['y_shift'][current_idx])
        shifted_img = shift(current_img_orig, temp_shift_vec, order=1)
        
        diff_img = ref_img - shifted_img
        
        ax_diff.clear()
        im = ax_diff.imshow(diff_img.T, origin='lower', cmap='bwr')
        ax_diff.set_title(f"Difference: Ref {state['ref_img_idx']} - Img {current_idx}")
        # fig.colorbar(im, ax=ax_diff, orientation='vertical') # Optional colorbar

        canvas.draw()

    def on_image_select(*args):
        """Called when a new image is selected from the dropdown."""
        idx = int(img_var.get())
        state['current_img_idx'] = idx
        
        # Update sliders to the value for the new image
        x_slider_var.set(state['x_shift'][idx])
        y_slider_var.set(state['y_shift'][idx])
        
        update_displays()

    def on_ref_select(*args):
        """Called when a new reference image is selected."""
        state['ref_img_idx'] = int(ref_var.get())
        update_displays()

    def on_accept():
        """Update the global state with the tuned shifts."""
        ZSTACK_STATE['x_shift'] = state['x_shift']
        ZSTACK_STATE['y_shift'] = state['y_shift']
        messagebox.showinfo("Success", "Alignment shifts have been updated.")
        root.destroy()

    # --- Controls ---
    # Image selection
    tk.Label(control_frame, text="Image to Tune:").pack(side=tk.LEFT)
    img_var = tk.StringVar(value=str(state['current_img_idx']))
    img_menu = tk.OptionMenu(control_frame, img_var, *[str(i) for i in range(nz)], command=on_image_select)
    img_menu.pack(side=tk.LEFT)

    # Reference selection
    tk.Label(control_frame, text="Reference Image:").pack(side=tk.LEFT, padx=(10,0))
    ref_var = tk.StringVar(value=str(state['ref_img_idx']))
    ref_menu = tk.OptionMenu(control_frame, ref_var, *[str(i) for i in range(nz)], command=on_ref_select)
    ref_menu.pack(side=tk.LEFT)

    # Sliders
    max_s = ZSTACK_STATE.get('maxshift', 10)
    x_slider_var = tk.DoubleVar(value=state['x_shift'][0])
    y_slider_var = tk.DoubleVar(value=state['y_shift'][0])
    
    tk.Label(control_frame, text="X Shift:").pack(side=tk.LEFT, padx=(20,0))
    x_slider = tk.Scale(control_frame, from_=-max_s, to=max_s, variable=x_slider_var, orient=tk.HORIZONTAL, resolution=0.01, command=update_displays, length=150)
    x_slider.pack(side=tk.LEFT)
    
    tk.Label(control_frame, text="Y Shift:").pack(side=tk.LEFT, padx=(10,0))
    y_slider = tk.Scale(control_frame, from_=-max_s, to=max_s, variable=y_slider_var, orient=tk.HORIZONTAL, resolution=0.01, command=update_displays, length=150)
    y_slider.pack(side=tk.LEFT)

    # Action buttons
    tk.Button(control_frame, text="Accept", command=on_accept).pack(side=tk.RIGHT, padx=10)
    tk.Button(control_frame, text="Cancel", command=root.destroy).pack(side=tk.RIGHT)

    # Initial display
    on_image_select()

    root.mainloop()

if __name__ == "__main__":
    print("--- Testing zstack_tune ---")

    # Setup dummy state
    nz = 10
    stack = np.zeros((50, 50, nz))
    obj = np.zeros((50,50)); obj[22:27, 22:27] = 1
    
    # Create a misaligned stack
    x_shifts_true = np.linspace(0, 3, nz)
    y_shifts_true = np.linspace(0, -2, nz)
    for i in range(nz):
        stack[:,:,i] = shift(obj, (x_shifts_true[i], y_shifts_true[i]))
        
    ZSTACK_STATE['image_stack'] = stack
    # Start with zero shifts
    ZSTACK_STATE['x_shift'] = np.zeros(nz)
    ZSTACK_STATE['y_shift'] = np.zeros(nz)
    ZSTACK_STATE['maxshift'] = 5

    print("Launching Z-Stack Tuning GUI...")
    zstack_tune()

    print("\nGUI closed. Final shifts:")
    print(f"  X: {np.round(ZSTACK_STATE['x_shift'], 2)}")
    print(f"  Y: {np.round(ZSTACK_STATE['y_shift'], 2)}")
    print(f"(Ideal shifts should be approx {-x_shifts_true})")

    print("\nTest complete.")
