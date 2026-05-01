import numpy as np
import os
import tkinter as tk
from tkinter import messagebox, simpledialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Placeholder for common blocks or global state
try:
    from zstack_common import ZSTACK_STATE
    from axis_com import AXIS_STATE
except ImportError:
    ZSTACK_STATE = {}
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def HANDLE_VALUE(handle, value, set_val=False):
    """Placeholder for updating a data buffer."""
    if set_val:
        if 'Data' not in AXIS_STATE:
            AXIS_STATE['Data'] = [None] * 10
        if 0 <= handle < len(AXIS_STATE['Data']):
            AXIS_STATE['Data'][handle] = value
            print(f"RGB Image data updated in buffer {handle}.")

def PlotBuf(buf_num):
    """Placeholder for plotting a buffer."""
    print(f"Plotting RGB image from buffer {buf_num}")

def buffer(prompt, **kwargs):
    """Placeholder for buffer selection dialog."""
    res = simpledialog.askinteger(prompt, prompt, initialvalue=1)
    return [res] if res is not None else -1

def zstack_pickcolor():
    """
    GUI to create a 3-color image by selecting R, G, B images from a Z-stack.
    """
    # --- Get Data from Global State ---
    image_stack = ZSTACK_STATE.get('image_stack')
    filename_list = ZSTACK_STATE.get('filename_list', [])

    if image_stack is None or image_stack.ndim != 3:
        messagebox.showerror("Error", "No valid 3D image stack found in ZSTACK_STATE.")
        return

    nz = image_stack.shape[2]
    if not filename_list:
        filename_list = [f"Image {i}" for i in range(nz)]

    # --- GUI Setup ---
    root = tk.Tk()
    root.title("Z-Stack Color Picker")

    # --- Main Frames ---
    plot_frame = tk.Frame(root)
    plot_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
    control_frame = tk.Frame(root)
    control_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

    # --- Matplotlib Figures ---
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    ax_r, ax_g, ax_b = axes
    canvas = FigureCanvasTkAgg(fig, master=plot_frame)
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def update_plots():
        """Update the R, G, B image displays."""
        try:
            r_idx = int(r_var.get())
            g_idx = int(g_var.get())
            b_idx = int(b_var.get())
        except (ValueError, tk.TclError):
            return

        # Red Channel
        ax_r.clear()
        ax_r.imshow(image_stack[:, :, r_idx].T, origin='lower', cmap='Reds_r')
        ax_r.set_title(f"Red: {os.path.basename(filename_list[r_idx])}")
        ax_r.axis('off')

        # Green Channel
        ax_g.clear()
        ax_g.imshow(image_stack[:, :, g_idx].T, origin='lower', cmap='Greens_r')
        ax_g.set_title(f"Green: {os.path.basename(filename_list[g_idx])}")
        ax_g.axis('off')

        # Blue Channel
        ax_b.clear()
        ax_b.imshow(image_stack[:, :, b_idx].T, origin='lower', cmap='Blues_r')
        ax_b.set_title(f"Blue: {os.path.basename(filename_list[b_idx])}")
        ax_b.axis('off')
        
        canvas.draw()

    # --- Control Panel ---
    # Dropdown menus for R, G, B selection
    options = [str(i) for i in range(nz)]
    
    r_var = tk.StringVar(value='0')
    g_var = tk.StringVar(value=str(nz // 2))
    b_var = tk.StringVar(value=str(nz - 1))
    
    r_var.trace("w", lambda *args: update_plots())
    g_var.trace("w", lambda *args: update_plots())
    b_var.trace("w", lambda *args: update_plots())

    tk.Label(control_frame, text="Red:").pack(side=tk.LEFT)
    tk.OptionMenu(control_frame, r_var, *options).pack(side=tk.LEFT)
    tk.Label(control_frame, text="Green:").pack(side=tk.LEFT, padx=(10,0))
    tk.OptionMenu(control_frame, g_var, *options).pack(side=tk.LEFT)
    tk.Label(control_frame, text="Blue:").pack(side=tk.LEFT, padx=(10,0))
    tk.OptionMenu(control_frame, b_var, *options).pack(side=tk.LEFT)

    def on_accept():
        r_idx = int(r_var.get())
        g_idx = int(g_var.get())
        b_idx = int(b_var.get())

        r_img = image_stack[:, :, r_idx]
        g_img = image_stack[:, :, g_idx]
        b_img = image_stack[:, :, b_idx]

        def normalize(data):
            dmin, dmax = np.min(data), np.max(data)
            if dmax > dmin:
                return ((data - dmin) / (dmax - dmin) * 255)
            return data

        r_norm = normalize(r_img)
        g_norm = normalize(g_img)
        b_norm = normalize(b_img)

        rgb_img = np.stack([r_norm, g_norm, b_norm], axis=-1)

        dl = f"R:{r_idx} G:{g_idx} B:{b_idx}"
        s_rgb = {
            't': '3d',
            'x': np.arange(rgb_img.shape[0]),
            'y': np.arange(rgb_img.shape[1]),
            'd': rgb_img,
            'dl': dl, 'xl': 'X', 'yl': 'Y', 'zl': 'RGB'
        }
        
        bt = buffer(prompt='Store RGB image in buffer #')
        if bt != -1:
            cur_buf = bt[0]
            HANDLE_VALUE(cur_buf, s_rgb, set_val=True)
            PlotBuf(cur_buf)
        
        root.destroy()

    # Action Buttons
    tk.Button(control_frame, text="Accept", command=on_accept).pack(side=tk.RIGHT, padx=10)
    tk.Button(control_frame, text="Cancel", command=root.destroy).pack(side=tk.RIGHT)

    update_plots()
    root.mainloop()

if __name__ == "__main__":
    print("--- Testing zstack_pickcolor ---")

    # Setup dummy state
    nz = 10
    stack = np.zeros((50, 50, nz))
    # Red feature in focus at z=2
    stack[10:20, 10:20, 2] = 1
    # Green feature in focus at z=5
    stack[30:40, 10:20, 5] = 1
    # Blue feature in focus at z=8
    stack[20:30, 30:40, 8] = 1
    
    ZSTACK_STATE['image_stack'] = stack
    ZSTACK_STATE['filename_list'] = [f"z_{i}.tif" for i in range(nz)]

    print("Launching Z-Stack Color Picker GUI...")
    zstack_pickcolor()

    print("\nTest complete.")
