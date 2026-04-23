import tkinter as tk
import numpy as np

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE
from ax_color import get_color

def ax_colorbar(destroy=False):
    """
    Displays a vertical color bar in the designated draw window.
    The low and high limits are displayed in AXIS separately.
    
    :param destroy: If True, remove the colorbar (clear the window).
    """
    
    # Get the colorbar canvas from the global state
    colorbar_canvas = AXIS_STATE.get('ColorbarPlot')
    
    if not colorbar_canvas:
        print("Error: ColorbarPlot canvas not found in AXIS_STATE.")
        return

    # Get color indices (names)
    white_color = get_color(AXIS_STATE.get('ax_white_color_index', 'white'))
    black_color = get_color(AXIS_STATE.get('ax_black_color_index', 'black'))
    
    # Clear the canvas
    colorbar_canvas.delete("all")
    colorbar_canvas.config(bg=white_color)

    if destroy:
        return

    # Get Z-range limits
    z_min = AXIS_STATE['Zrng'][0]
    z_max = AXIS_STATE['Zrng'][1]

    # Check for aberrant case when all data is same value (min = max) or zero
    if z_min == z_max:
        if z_min == 0:
            delta = 0.002
        else:
            delta = z_min / 1000.0
        z_min = z_min - delta / 2.0
        z_max = z_max + delta / 2.0
        # Update state? The original code modifies Zrng locally or globally?
        # IDL passes by reference or uses common block. Here we update state.
        AXIS_STATE['Zrng'][0] = z_min
        AXIS_STATE['Zrng'][1] = z_max

    # Draw the colorbar
    # In Tkinter, we can draw a series of rectangles to simulate a gradient
    
    width = colorbar_canvas.winfo_width()
    height = colorbar_canvas.winfo_height()
    
    # If dimensions are 1 (not yet packed/updated), use defaults or wait
    if width <= 1: width = 20
    if height <= 1: height = 300
        
    # Number of color steps
    # Mimicking bottom=ax_low_color_index, ncolors=...
    # In our Python palette, we don't have a continuous 256 color table loaded.
    # We need to simulate the current color map (gamma corrected grayscale usually).
    
    n_steps = 256
    
    # Get current gamma from state (if available) or default
    # Assuming a grayscale ramp for now as per standard image display
    # Gamma correction: V_out = V_in ^ (1/gamma)
    # But here we just want to show the scale.
    
    # For a simple grayscale bar:
    for i in range(n_steps):
        # Calculate color value (0-255)
        # Inverted because canvas y=0 is top
        val = int(255 * (i / (n_steps - 1)))
        
        # Apply gamma if needed (placeholder)
        # val = int(255 * ((i / (n_steps - 1)) ** (1/gamma)))
        
        hex_color = f'#{val:02x}{val:02x}{val:02x}'
        
        y0 = height - int(height * ((i + 1) / n_steps))
        y1 = height - int(height * (i / n_steps))
        
        colorbar_canvas.create_rectangle(0, y0, width, y1, fill=hex_color, outline=hex_color)

    # Draw outline
    colorbar_canvas.create_rectangle(0, 0, width, height, outline=black_color)

    # Note: The original IDL code relies on 'colorbar_dwf' to draw ticks and labels.
    # In this Tkinter version, the labels (Zmin, Zmax) are handled by separate text widgets
    # in the main dialog (axis_dialog.py), so we only draw the gradient here.
    
    # If we needed ticks on the canvas itself:
    # colorbar_canvas.create_line(width, 0, width-5, 0, fill=black_color) # Top tick
    # colorbar_canvas.create_line(width, height, width-5, height, fill=black_color) # Bottom tick

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.title("ax_colorbar Test")
    
    # Create a dummy canvas
    test_canvas = tk.Canvas(root, width=30, height=300, bg='white')
    test_canvas.pack(padx=20, pady=20)
    
    # Setup state
    AXIS_STATE['ColorbarPlot'] = test_canvas
    AXIS_STATE['Zrng'] = [0.0, 100.0]
    
    # Run
    # Need to wait for window to draw to get dimensions, or force update
    root.update()
    ax_colorbar()
    
    tk.Button(root, text="Destroy", command=lambda: ax_colorbar(destroy=True)).pack()
    tk.Button(root, text="Redraw", command=lambda: ax_colorbar()).pack()
    
    root.mainloop()
