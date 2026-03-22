import tkinter as tk
from tkinter import colorchooser
import numpy as np

def get_color_table():
    """
    Placeholder function to get the current color table.
    In a real application, this would retrieve the active colormap.
    For this example, we'll generate a simple grayscale ramp.
    """
    # A color table is typically a list of (R, G, B) tuples.
    # Let's create a 256-entry grayscale table.
    table = []
    for i in range(256):
        table.append(f"#{i:02x}{i:02x}{i:02x}") # Hex color string
    return table

def cindex():
    """
    Displays the color indices of the currently loaded color table.
    
    This is a Python conversion of the IDL procedure CIndex.
    It creates a window displaying a grid of 256 colors with their index numbers.
    """
    
    # Get the current color table
    color_table = get_color_table()
    num_colors = len(color_table)
    
    # --- Create the UI Window ---
    root = tk.Tk()
    root.title("Color Index Numbers")
    
    # Menu bar
    menubar = tk.Menu(root)
    filemenu = tk.Menu(menubar, tearoff=0)
    filemenu.add_command(label="Change Colors", command=lambda: print("Change Colors clicked (Placeholder)"))
    menubar.add_cascade(label="Control", menu=filemenu)
    root.config(menu=menubar)
    
    # --- Create a canvas to draw the color swatches ---
    # IDL size: 496x400. 16 cols x 16 rows.
    # Swatch size: 31x25
    swatch_w = 31
    swatch_h = 25
    cols = 16
    rows = 16
    
    canvas_w = cols * swatch_w
    canvas_h = rows * swatch_h
    
    canvas = tk.Canvas(root, width=canvas_w, height=canvas_h)
    canvas.pack(fill="both", expand=True)
    
    # --- Draw the color grid ---
    for i in range(num_colors):
        row = i // cols
        col = i % cols
        
        # IDL draws bottom-up in the loop (i=0 is bottom row in IDL logic usually, but here it's top-down)
        # The IDL code: y = [yindex, yindex+25...] where yindex starts at 0 and increments.
        # In IDL, (0,0) is usually bottom-left. In Tkinter, (0,0) is top-left.
        # Let's stick to standard top-left to bottom-right reading order (0 to 255).
        
        x0 = col * swatch_w
        y0 = row * swatch_h
        x1 = x0 + swatch_w
        y1 = y0 + swatch_h
        
        # Get the color for this index
        color_hex = color_table[i]
        
        # Draw the colored rectangle
        canvas.create_rectangle(x0, y0, x1, y1, fill=color_hex, outline="")
        
        # Determine text color (black or white) for good contrast
        # IDL uses "opposite" color: 255-color.
        # We'll use a brightness check for better readability.
        try:
            r, g, b = int(color_hex[1:3], 16), int(color_hex[3:5], 16), int(color_hex[5:7], 16)
            brightness = (r * 299 + g * 587 + b * 114) / 1000
            text_color = 'white' if brightness < 128 else 'black'
            
            # Or strictly following IDL's "opposite" logic (255 - index):
            # This assumes the colormap is grayscale or has a specific structure.
            # For a general colormap, brightness check is safer.
            # Let's stick to brightness.
            
        except ValueError:
            text_color = 'red'
            
        # Draw the index number
        # IDL: XYOutS, xindex+8, yindex-15
        canvas.create_text(x0 + swatch_w / 2, y0 + swatch_h / 2, text=str(i), fill=text_color, font=("Arial", 8))

    root.mainloop()

if __name__ == "__main__":
    print("--- Testing cindex ---")
    cindex()
