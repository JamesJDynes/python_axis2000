import numpy as np
import os
from tkinter import filedialog
import imageio

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def stack_rb(filename):
    """Placeholder for reading a binary stack (.ncb) file."""
    print(f"Reading stack from file: {filename}")
    # Simulate loading a stack and populating global state
    # Let's assume the stack is stored in AXIS_STATE
    AXIS_STATE['image_stack'] = np.random.rand(50, 50, 10) * 255

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def ncb_to_mpg(file=None):
    """
    Converts a .ncb stack into a movie file (MPG, MP4, or GIF).
    
    Args:
        file (str, optional): The path to the input .ncb file. If not provided,
                              a dialog is opened.
    """
    
    if not file:
        file = filedialog.askopenfilename(
            title="Select .ncb stack file",
            filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")]
        )
    
    if not file:
        return
        
    # --- Read the stack ---
    stack_rb(file)
    imstk = AXIS_STATE.get('image_stack')
    
    if imstk is None:
        print("Error: No image stack loaded.")
        return
        
    # --- Prepare for saving ---
    t = ax_name(file)
    output_file = filedialog.asksaveasfilename(
        title="Save Movie As...",
        initialfile=f"{t[1]}.mp4",
        defaultextension=".mp4",
        filetypes=[
            ("MP4 Movie", "*.mp4"),
            ("GIF Animation", "*.gif"),
            ("All files", "*.*")
        ]
    )
    
    if not output_file:
        return
        
    # --- Normalize and scale the stack for video encoding ---
    # The IDL code scales to 16-239, which is a common range for video (YUV).
    # For modern codecs and formats like MP4/GIF, scaling to 0-255 is standard.
    
    min_val = np.min(imstk)
    max_val = np.max(imstk)
    
    if max_val == min_val:
        print("Cannot create movie from a flat (constant value) stack.")
        return
        
    # Normalize to 0-1 range
    normalized_stack = (imstk - min_val) / (max_val - min_val)
    # Scale to 0-255 and convert to unsigned 8-bit integer
    scaled_stack_uint8 = (normalized_stack * 255).astype(np.uint8)
    
    # The stack shape in IDL is (nx, ny, n_frames).
    # imageio expects (n_frames, ny, nx). We need to transpose.
    # (nx, ny, n_frames) -> (n_frames, ny, nx)
    video_stack = scaled_stack_uint8.transpose(2, 1, 0)
    
    # --- Create the movie ---
    print(f"Creating movie: {output_file}")
    
    try:
        # Use imageio to write the movie. It handles different formats via extension.
        # The IDL code uses a framerate of 50. This is likely a relative speed.
        # Let's use a standard fps like 10.
        imageio.mimwrite(output_file, video_stack, fps=10)
        
        print("Movie creation complete.")
        
    except Exception as e:
        print(f"Error creating movie: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ncb_to_mpg ---")
    
    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    filedialog.askopenfilename = lambda **kwargs: "dummy_stack.ncb"
    filedialog.asksaveasfilename = lambda **kwargs: "test_movie.mp4"
    
    # Run the function
    ncb_to_mpg()
    
    # Verify output
    output_file = "test_movie.mp4"
    if os.path.exists(output_file):
        print(f"\nVerified that '{output_file}' was created.")
        os.remove(output_file)
        print("Test passed.")
    else:
        print("Test failed: Output file not created.")
        
    print("\nTest complete.")
