import matplotlib.pyplot as plt
import matplotlib.colorbar as cbar
import matplotlib.ticker as ticker
import numpy as np

def colorbar_dwf(bottom=0, charsize=1.0, color='black', divisions=6, 
                 format_str='{:d}', position=None, max_val=None, min_val=0, 
                 ncolors=256, title='', vertical=False, top=False, right=False, 
                 minor=2, range_val=None, font=None, ticklen=0.2, **kwargs):
    """
    Adds a color bar to the current graphics window.
    
    This is a Python conversion of the IDL procedure COLORBAR_DWF.
    It uses matplotlib to replicate the functionality.
    
    Args:
        bottom (int): Lowest color index (not directly applicable in matplotlib, handled via cmap range).
        charsize (float): Character size scaling.
        color (str): Color of outline and characters.
        divisions (int): Number of major tick divisions.
        format_str (str): Format string for annotations (e.g., '{:d}' for integer).
        position (list): [left, bottom, right, top] in normalized coordinates (0-1).
        max_val (float): Maximum data value.
        min_val (float): Minimum data value.
        ncolors (int): Number of colors in the bar.
        title (str): Title for the color bar.
        vertical (bool): If True, draw vertical bar.
        top (bool): If True, labels on top (horizontal only).
        right (bool): If True, labels on right (vertical only).
        minor (int): Number of minor ticks.
        range_val (list): [min, max] alternative to min_val/max_val.
        font (str): Font name (optional).
        ticklen (float): Tick length (not directly mapped 1:1, used as size factor).
    """
    
    # Handle range
    if range_val is not None:
        min_val = range_val[0]
        max_val = range_val[1]
    
    if max_val is None:
        max_val = ncolors

    # Default positions if not provided
    if position is None:
        if vertical:
            position = [0.88, 0.15, 0.95, 0.95] # [left, bottom, right, top]
        else:
            position = [0.15, 0.88, 0.95, 0.95]
            
    # Convert IDL position [x0, y0, x1, y1] to matplotlib [left, bottom, width, height]
    left = position[0]
    bottom_pos = position[1]
    width = position[2] - position[0]
    height = position[3] - position[1]
    
    # Get current figure or create one
    fig = plt.gcf()
    
    # Create axes for colorbar
    cax = fig.add_axes([left, bottom_pos, width, height])
    
    # Create dummy mappable
    cmap = plt.get_cmap('viridis', ncolors) # Default cmap, discretized
    norm = plt.Normalize(vmin=min_val, vmax=max_val)
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])
    
    # Orientation
    orientation = 'vertical' if vertical else 'horizontal'
    
    # Draw colorbar
    cb = fig.colorbar(sm, cax=cax, orientation=orientation)
    
    # Ticks
    # IDL 'divisions' is number of intervals, so ticks = divisions + 1
    # Matplotlib locator
    locator = ticker.LinearLocator(numticks=divisions + 1)
    cb.locator = locator
    cb.update_ticks()
    
    # Minor ticks
    if minor > 0:
        cb.ax.minorticks_on()
        # Matplotlib doesn't have a simple "number of minor ticks" locator exposed easily
        # for colorbars without more complex setup, but default auto-minor is usually fine.
        # Or use AutoMinorLocator(n=minor+1)
        if vertical:
            cb.ax.yaxis.set_minor_locator(ticker.AutoMinorLocator(n=minor+1))
        else:
            cb.ax.xaxis.set_minor_locator(ticker.AutoMinorLocator(n=minor+1))

    # Format
    # IDL format '(I5)' -> integer. Python '{:d}' or '{:.0f}'
    # We accept Python format strings.
    # If the user passed an IDL format like '(I5)', we might need to adapt, 
    # but for now assume Python format.
    # cb.formatter = ticker.FormatStrFormatter(format_str) # Simple formatter
    # cb.update_ticks()

    # Labels and Title
    cb.set_label(title, color=color, size=10*charsize)
    
    # Tick parameters (color, size, location)
    tick_params = {
        'colors': color,
        'labelsize': 10*charsize,
        'length': 5 * ticklen * 5 # Scaling factor guess
    }
    
    if vertical:
        if right:
            cax.yaxis.set_ticks_position('right')
            cax.yaxis.set_label_position('right')
        else:
            cax.yaxis.set_ticks_position('left')
            cax.yaxis.set_label_position('left')
    else:
        if top:
            cax.xaxis.set_ticks_position('top')
            cax.xaxis.set_label_position('top')
        else:
            cax.xaxis.set_ticks_position('bottom')
            cax.xaxis.set_label_position('bottom')
            
    cb.ax.tick_params(**tick_params)
    
    # Outline color
    cb.outline.set_edgecolor(color)
    
    # Font (if specified)
    if font:
        # Setting font family globally for the axes
        for label in (cb.ax.get_xticklabels() + cb.ax.get_yticklabels()):
            label.set_fontname(font)
            
    # Force draw
    plt.draw()

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing colorbar_dwf ---")
    
    # Create a dummy plot
    plt.figure(figsize=(8, 6))
    plt.imshow(np.random.rand(10, 10), cmap='viridis', extent=[0, 10, 0, 10])
    plt.title("Main Plot")
    
    # Add a horizontal colorbar at the bottom
    print("Adding horizontal colorbar...")
    colorbar_dwf(
        position=[0.15, 0.05, 0.85, 0.1],
        min_val=0, max_val=100,
        title="Intensity (Horizontal)",
        divisions=5
    )
    
    # Add a vertical colorbar on the right
    print("Adding vertical colorbar...")
    colorbar_dwf(
        vertical=True,
        position=[0.9, 0.15, 0.95, 0.85],
        min_val=-10, max_val=10,
        title="Elevation (Vertical)",
        right=True,
        color='blue'
    )
    
    plt.show()
