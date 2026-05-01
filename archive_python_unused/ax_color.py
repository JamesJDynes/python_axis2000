import tkinter as tk
from tkinter import colorchooser

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# In Python, we don't directly manipulate a hardware color table (TVLCT).
# Instead, we define colors by their RGB values (e.g., '#RRGGBB' hex strings).
# This module will define a standard palette of colors and provide functions
# to access them.

# --- Standard Color Definitions ---
# These mimic the hardcoded colors in the IDL script.
# The names correspond to the ax_colorXX_index variables.
COLOR_PALETTE = {
    'black':    '#000000',
    'red':      '#FF0000',
    'green':    '#009600',
    'blue':     '#0000FF',
    'magenta':  '#FF00FF',
    'lime':     '#33FF00',
    'sky':      '#00C8FF',
    'brown':    '#CD9700',
    'gold':     '#FFBB00',
    'purple':   '#C837FF',
    'rose':     '#FF7F7F',
    'yelgrn':   '#70DA93',
    'cyan':     '#327DFF',
    'orange':   '#FF7F00',
    'yellow':   '#FFFF00',
    'white':    '#FFFFFF',
}

# --- Mapping to AXIS_STATE for consistency ---
# This part updates the global state with the color names for reference
# by other parts of the application that might expect the IDL variable names.
def initialize_color_indices():
    """
    Populates the AXIS_STATE with color names, mimicking the IDL common block.
    """
    # In IDL, these were indices. In Python, they are string names/hex codes.
    AXIS_STATE['ax_color00_index'] = 'black'
    AXIS_STATE['ax_color01_index'] = 'red'
    AXIS_STATE['ax_color02_index'] = 'green'
    AXIS_STATE['ax_color03_index'] = 'blue'
    AXIS_STATE['ax_color04_index'] = 'magenta'
    AXIS_STATE['ax_color05_index'] = 'lime'
    AXIS_STATE['ax_color06_index'] = 'sky'
    AXIS_STATE['ax_color07_index'] = 'brown'
    AXIS_STATE['ax_color08_index'] = 'gold'
    AXIS_STATE['ax_color09_index'] = 'purple'
    AXIS_STATE['ax_color10_index'] = 'rose'
    AXIS_STATE['ax_color11_index'] = 'yelgrn'
    AXIS_STATE['ax_color12_index'] = 'cyan'
    AXIS_STATE['ax_color13_index'] = 'orange'
    AXIS_STATE['ax_color14_index'] = 'yellow'
    AXIS_STATE['ax_color15_index'] = 'white'

    # Default assignments
    AXIS_STATE['ax_black_color_index'] = 'black'
    AXIS_STATE['ax_white_color_index'] = 'white'
    AXIS_STATE['ax_image_bkgd_color_index'] = 'black'
    AXIS_STATE['ax_image_axes_color_index'] = 'white'
    AXIS_STATE['ax_plot_bkgd_color_index'] = 'black'
    AXIS_STATE['ax_plot_axes_color_index'] = 'white'

def get_color(color_name_or_index):
    """
    Retrieves the hex code for a given color name.
    This is a helper to abstract away the palette dictionary.
    """
    return COLOR_PALETTE.get(color_name_or_index, '#000000') # Default to black

def ax_color(show=False, noload=False):
    """
    Establishes the color table and color_index variables for AXIS.
    In Python, this primarily means setting up the standard color palette
    and default color assignments in the global state.
    
    :param show: If True, displays the color palette.
    :param noload: In IDL, this prevented loading a user-defined table.
                   In Python, this might be used to reset to defaults.
    """
    # The original IDL code manipulated the hardware color table.
    # In Python/Tkinter, we work with color names and hex codes directly.
    # The main purpose of this function is to initialize the color names
    # in the global state.
    
    initialize_color_indices()
    
    if show:
        show_color_palette()

def show_color_palette():
    """
    Displays the standard color palette in a new Tkinter window.
    """
    win = tk.Toplevel()
    win.title("aXis2000 Color Palette")
    
    row = 0
    col = 0
    for name, hex_code in COLOR_PALETTE.items():
        frame = tk.Frame(win, borderwidth=1, relief=tk.RAISED)
        frame.grid(row=row, column=col, padx=2, pady=2)
        
        color_swatch = tk.Label(frame, bg=hex_code, width=10, height=2)
        color_swatch.pack()
        
        tk.Label(frame, text=name).pack()
        
        col += 1
        if col > 3:
            col = 0
            row += 1

if __name__ == "__main__":
    # Test the color setup and display
    root = tk.Tk()
    root.title("ax_color Test")
    
    # Initialize the colors
    ax_color()
    
    # Verify that the state is populated
    print("White color:", get_color(AXIS_STATE['ax_white_color_index']))
    print("Red color:", get_color(AXIS_STATE['ax_color01_index']))
    
    # Button to show the palette
    tk.Button(root, text="Show Color Palette", command=show_color_palette).pack(pady=20, padx=20)
    
    root.mainloop()
