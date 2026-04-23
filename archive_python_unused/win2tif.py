import numpy as np
import matplotlib.pyplot as plt
from tkinter import filedialog
from PIL import Image
import os

def win2tif(fig=None, file=None, **kwargs):
    """
    Saves the current figure to a TIFF file.

    This is a Python conversion of the IDL procedure WIN2TIF.
    It captures the figure content and saves it using Pillow.

    Args:
        fig (matplotlib.figure.Figure, optional): The figure to save. 
                                                  If None, the current figure is used.
        file (str, optional): The path to the output TIFF file. If not provided,
                              a dialog is opened.
    """
    if fig is None:
        fig = plt.gcf()

    if not file:
        file = filedialog.asksaveasfilename(
            title="Save as TIFF",
            defaultextension=".tif",
            filetypes=[("TIFF files", "*.tif"), ("All files", "*.*")]
        )
    
    if not file:
        print("Save cancelled.")
        return

    try:
        # To mimic IDL's TVRD, we render the canvas to a numpy array first.
        # This gives us the raw pixel data.
        canvas = fig.canvas
        canvas.draw()
        
        # Get the RGBA buffer from the canvas
        buf = canvas.buffer_rgba()
        
        # Convert the buffer to a numpy array
        X = np.frombuffer(buf, dtype=np.uint8)
        
        # Reshape to image dimensions
        # Note: canvas.get_width_height() returns (width, height)
        width, height = canvas.get_width_height()
        # The array is flat, so we reshape it to (height, width, 4 channels)
        image_array = X.reshape(height, width, 4)
        
        # Create a Pillow image from the array
        img = Image.fromarray(image_array)
        
        # Save as TIFF
        img.save(file, format='TIFF')
        
        print(f"Figure successfully saved to '{file}'")

    except Exception as e:
        print(f"An error occurred while saving the TIFF file: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing win2tif ---")

    # Create a sample plot
    fig, ax = plt.subplots()
    ax.plot([1, 2, 3], [4, 5, 6], label="Test Data")
    ax.set_title("Test Plot for TIFF Saving")
    ax.legend()

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    dummy_file = "test_output.tif"
    filedialog.asksaveasfilename = lambda **kwargs: dummy_file

    # Run the function
    win2tif(fig=fig)

    # Verification
    if os.path.exists(dummy_file):
        print(f"Successfully created TIFF file: {dummy_file}")
        # Optional: Open and check dimensions
        with Image.open(dummy_file) as saved_img:
            print(f"  Image size: {saved_img.size}")
            assert saved_img.size[0] > 0
        
        print("Test passed.")
        # Cleanup
        os.remove(dummy_file)
    else:
        print("Test failed: Output file not created.")

    print("\nTest complete.")
    # Close the plot window created for the test
    plt.close(fig)
