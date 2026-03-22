import numpy as np
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import filedialog, simpledialog
import os

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def spc_load(file=None):
    """Placeholder for loading a spectrum file."""
    print(f"Loading spectrum from: {file}")
    # Return dummy data
    x = np.linspace(0, 100, 101)
    d = 10 * np.sin(x / 10) + np.random.rand(101) * 2
    return {'t': '1d', 'x': x, 'd': d, 'dl': os.path.basename(file), 'xl': 'Time (s)'}

def get_text(prompt='', val='', group=None):
    res = simpledialog.askstring("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def echem_plot(file=None, group=None):
    """
    Generates a sequence of PNG files of a spectrum with a superimposed
    symbol and line to track progress, suitable for making a movie.
    
    Args:
        file (str, optional): Filename to read. If not provided, a dialog is opened.
        group (tk.Widget, optional): Parent widget for dialogs.
        
    Returns:
        dict: The data structure of the plotted spectrum.
    """
    
    if not file:
        file = filedialog.askopenfilename(
            title='Select current-time plot',
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
    if not file: return {}
    
    tmp = spc_load(file=file)
    if not tmp: return {}
    
    # --- Get plot labels from user ---
    header = get_text(prompt='Top label', val=tmp.get('dl', ''), group=group)
    x_label = get_text(prompt='X-axis label', val=tmp.get('xl', ''), group=group)
    y_label = get_text(prompt='Y-axis label', val='Current', group=group)
    
    tmp['dl'] = header
    tmp['xl'] = x_label
    tmp['yl'] = y_label
    
    # --- Setup plot ---
    fig, ax = plt.subplots(figsize=(8, 6))
    
    # Set y-axis limits with a 5% margin
    data_min, data_max = np.min(tmp['d']), np.max(tmp['d'])
    margin = 0.05 * (data_max - data_min)
    ax.set_ylim(data_min - margin, data_max + margin)
    
    # --- Generate and save frames ---
    output_dir = os.path.dirname(file)
    base_name = os.path.splitext(os.path.basename(file))[0]
    
    print(f"Generating {len(tmp['x']) - 1} frames...")
    
    for i in range(len(tmp['x'])):
        ax.clear() # Clear previous frame's content
        
        # Plot the full spectrum
        ax.plot(tmp['x'], tmp['d'], linewidth=2)
        
        # Plot the symbol at the current point
        ax.plot(tmp['x'][i], tmp['d'][i], 'o', markersize=8, color='red', zorder=5)
        
        # Plot the vertical line
        ax.plot([tmp['x'][i], tmp['x'][i]], [ax.get_ylim()[0], tmp['d'][i]], 
                linewidth=2, color='red', linestyle='--')
        
        # Set labels for each frame
        ax.set_title(header)
        ax.set_xlabel(x_label)
        ax.set_ylabel(y_label)
        ax.grid(True)
        
        # Save the frame as a PNG
        # Use zfill to ensure correct alphabetical sorting for movie creation
        frame_filename = os.path.join(output_dir, f"{base_name}_{str(i).zfill(4)}.png")
        fig.savefig(frame_filename)
        
        if i % 10 == 0:
            print(f"  ...saved frame {i}")
            
    plt.close(fig)
    print(f"Finished generating frames in {output_dir}")
    
    return tmp

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing echem_plot ---")
    
    # Create a dummy data file
    dummy_file = "echem_test.txt"
    # We don't need to write it since spc_load is mocked
    
    # Mock dialogs
    root = tk.Tk()
    root.withdraw()
    
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    simpledialog.askstring = lambda *args, **kwargs: kwargs.get('initialvalue', 'Test')
    
    # Run the function
    result = echem_plot()
    
    # Verify that some PNGs were created (simulated)
    # Check for the first and last expected files
    base_name = os.path.splitext(dummy_file)[0]
    first_frame = f"{base_name}_0000.png"
    last_frame_num = len(result['x']) - 1
    last_frame = f"{base_name}_{str(last_frame_num).zfill(4)}.png"
    
    if os.path.exists(first_frame):
        print(f"Verified that '{first_frame}' was created.")
        # Cleanup
        for i in range(len(result['x'])):
            fname = f"{base_name}_{str(i).zfill(4)}.png"
            if os.path.exists(fname):
                os.remove(fname)
    
    print("\nTest complete.")
