import numpy as np
import os
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
try:
    from bsif_com import BSIF_STATE
except ImportError:
    BSIF_STATE = {}

# --- Placeholder functions for missing modules ---
def stack_readlist(list_filename):
    """Placeholder for reading a list of filenames."""
    print(f"Reading file list from: {list_filename}")
    # Simulate a list of files
    return [f"image_{i:03d}.dat" for i in range(10)]

def read_stxm(filename, **kwargs):
    """Placeholder for reading a STXM file."""
    print(f"Reading STXM file: {filename}")
    # Simulate reading data
    sd = {'wavelength': 12398.52 / (280.0 + np.random.rand() * 10)}
    khz = np.random.rand(50, 50) * 255
    return sd, khz

def stack_movie(list_filename=None, zoom=2, text_height=12, 
                gifmovie_filename=None, spectrum_nc_filename=None, help=False):
    """
    Makes a movie out of a stack of images.
    """
    if help:
        print("stack_movie(list_filename, zoom=2, text_height=12, gifmovie_filename=None, spectrum_nc_filename=None)")
        return

    if not list_filename:
        list_filename = filedialog.askopenfilename(title="Select file list")
        if not list_filename:
            return

    filename_list = stack_readlist(list_filename)
    n_files = len(filename_list)

    if n_files < 2:
        print("No files in list for making a movie!")
        return

    # --- Setup Spectrum Plot if requested ---
    spectrum_ev = None
    spectrum_khz = None
    if spectrum_nc_filename:
        # In a real implementation, this would read the spectrum file
        # For now, we simulate it
        print(f"Got spectrum from file '{spectrum_nc_filename}'")
        spectrum_ev = np.linspace(280, 290, 100)
        spectrum_khz = np.exp(-((spectrum_ev - 285)**2) / 2)

    # --- Prepare for Animation ---
    fig = plt.figure()
    
    # Layout: Image on top, Spectrum on bottom (if present)
    if spectrum_nc_filename:
        ax_img = fig.add_subplot(2, 1, 1)
        ax_spec = fig.add_subplot(2, 1, 2)
    else:
        ax_img = fig.add_subplot(1, 1, 1)
        ax_spec = None

    # Pre-read first image to get dimensions
    sd, khz = read_stxm(filename_list[0])
    im = ax_img.imshow(khz, cmap='gray', animated=True)
    
    # Text annotation for energy and filename
    time_text = ax_img.text(0.02, 0.95, '', transform=ax_img.transAxes, color='white')
    
    # Spectrum line indicator
    if ax_spec:
        ax_spec.plot(spectrum_ev, spectrum_khz)
        ax_spec.set_xlabel('eV')
        ax_spec.set_ylabel('Intensity')
        line_indicator = ax_spec.axvline(x=spectrum_ev[0], color='r')

    def update(i):
        # Read current frame
        sd, khz = read_stxm(filename_list[i])
        this_ev = 12398.52 / sd['wavelength']
        
        # Update image
        im.set_array(khz)
        
        # Update text
        label = f"{this_ev:.2f} eV: {os.path.basename(filename_list[i])}"
        time_text.set_text(label)
        
        # Update spectrum indicator
        if ax_spec:
            line_indicator.set_xdata([this_ev])
            return im, time_text, line_indicator
        
        return im, time_text

    ani = animation.FuncAnimation(fig, update, frames=n_files, interval=200, blit=True)

    if gifmovie_filename:
        print(f"Saving GIF movie to {gifmovie_filename}...")
        try:
            ani.save(gifmovie_filename, writer='pillow', fps=5)
            print("GIF saved.")
        except Exception as e:
            print(f"Error saving GIF: {e}")
    else:
        plt.show()

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing stack_movie ---")

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: "dummy_list.txt"

    # Run the function (will display animation)
    print("Displaying animation...")
    stack_movie(list_filename="dummy_list.txt")
    
    print("\nTest complete.")
