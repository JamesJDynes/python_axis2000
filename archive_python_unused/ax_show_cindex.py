import tkinter as tk

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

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

def ax_show_cindex(group_leader=None):
    """
    Displays the color indices of the currently loaded color table.
    """
    
    # Get the current color table
    color_table = get_color_table()
    num_colors = len(color_table)
    
    # --- Create the UI Window ---
    if group_leader is None:
        root = tk.Tk()
        root.withdraw() # Hide the main root window if not part of a larger app
        top = tk.Toplevel(root)
    else:
        top = tk.Toplevel(group_leader)
        
    top.title("Color Indices")
    
    # --- Create a canvas to draw the color swatches ---
    canvas = tk.Canvas(top, width=400, height=400)
    canvas.pack(fill="both", expand=True)
    
    # --- Draw the color grid ---
    swatch_size = 25
    cols = 16
    
    for i in range(num_colors):
        row = i // cols
        col = i % cols
        
        x0 = col * swatch_size
        y0 = row * swatch_size
        x1 = x0 + swatch_size
        y1 = y0 + swatch_size
        
        # Get the color for this index
        color_hex = color_table[i]
        
        # Draw the colored rectangle
        canvas.create_rectangle(x0, y0, x1, y1, fill=color_hex, outline='gray')
        
        # Determine text color (black or white) for good contrast
        # A simple brightness calculation
        try:
            r, g, b = int(color_hex[1:3], 16), int(color_hex[3:5], 16), int(color_hex[5:7], 16)
            brightness = (r * 299 + g * 587 + b * 114) / 1000
            text_color = 'white' if brightness < 128 else 'black'
        except ValueError:
            text_color = 'red' # Error case
            
        # Draw the index number
        canvas.create_text(x0 + swatch_size / 2, y0 + swatch_size / 2, text=str(i), fill=text_color)

    # Adjust window size to fit content
    final_width = cols * swatch_size
    final_height = ((num_colors - 1) // cols + 1) * swatch_size
    canvas.config(width=final_width, height=final_height)
    
    if group_leader is None:
        top.mainloop()

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_show_cindex ---")
    
    # This will launch the GUI window displaying the color indices.
    ax_show_cindex()
    
    print("\nTest complete.")
