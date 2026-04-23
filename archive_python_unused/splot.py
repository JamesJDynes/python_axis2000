import matplotlib.pyplot as plt
import numpy as np

# Placeholder for common blocks or global state
# In a real application, these would be imported from a config module
AXIS_STATE = {
    'Axis_ID': None
}

def stag(struct, tag):
    """
    Checks if a dictionary (structure) has a specific key (tag).
    Equivalent to IDL's stag function (implied).
    """
    return tag in struct

def splot(s, oplot=False, dn=False, wb=False, charsize=1.5, color=None, zero=False, **kwargs):
    """
    Plots a 1D spectral structure.
    
    Args:
        s (dict): 1D structure {d:data, x:xaxis, ...}
        oplot (bool or int): If True, overplot. If int > 1, use as color index.
        dn (bool): If True, use normalization array (s['dn']) instead of data.
        wb (bool): If True, white on black. Default is black on white.
        charsize (float): Character size.
        color (int/str): Line color.
        zero (bool): If True, autoscale y from 0.
        **kwargs: Extra arguments passed to plot function.
    """
    
    if not isinstance(s, dict):
        print("Error: Input must be a dictionary structure.")
        return

    # Determine data to plot
    zdata = s.get('dn') if dn and 'dn' in s else s.get('d')
    
    if zdata is None or 'x' not in s:
        print("Error: Structure missing 'd' (or 'dn') or 'x' fields.")
        return

    xdata = s['x']
    
    # Determine colors
    # IDL colors: 0=Black, 255=White (usually)
    # Matplotlib: 'k'=Black, 'w'=White
    
    line_color = 'k' # Default black line
    bg_color = 'w'   # Default white background
    
    if wb:
        line_color = 'w'
        bg_color = 'k'
        
    if color is not None:
        # Map IDL color index to matplotlib color if possible, or use raw value
        # For simplicity, if color is int, we might map 0->k, 255->w, others->?
        if color == 0: line_color = 'k'
        elif color == 255: line_color = 'w'
        elif color == 128: line_color = 'gray'
        else: line_color = 'b' # Default to blue for other indices?
    
    # Handle overplot logic
    if oplot:
        if color is None:
            line_color = 'gray' # Default overplot color
        if isinstance(oplot, int) and oplot > 1:
            # Map oplot value to color
            # This is specific to IDL's color table. 
            # We'll just use a cycle or specific map.
            colors = ['r', 'g', 'b', 'c', 'm', 'y']
            line_color = colors[oplot % len(colors)]
            
        plt.plot(xdata, zdata, color=line_color, **kwargs)
        
    else:
        # New plot
        fig, ax = plt.subplots()
        
        # Set background
        # fig.patch.set_facecolor(bg_color) # Figure bg
        # ax.set_facecolor(bg_color)        # Axes bg
        
        # Labels
        xl = s.get('xl', '')
        yl = s.get('yl', '')
        dl = s.get('dl', '')
        
        ax.set_xlabel(xl, fontsize=charsize*10) # Scaling charsize
        ax.set_ylabel(yl, fontsize=charsize*10)
        ax.set_title(dl, fontsize=charsize*10)
        
        # Plot
        ax.plot(xdata, zdata, color=line_color, **kwargs)
        
        # Y-axis scaling
        if zero:
            ax.set_ylim(bottom=0)
            
        # Show plot (blocking in standard script, non-blocking in interactive)
        plt.show()

if __name__ == "__main__":
    # Test harness
    print("--- Testing splot ---")
    
    x = np.linspace(0, 10, 100)
    y1 = np.sin(x)
    y2 = np.cos(x)
    
    struct1 = {'t': '1d', 'x': x, 'd': y1, 'xl': 'Time (s)', 'yl': 'Amplitude', 'dl': 'Sine Wave'}
    struct2 = {'t': '1d', 'x': x, 'd': y2, 'dl': 'Cosine Wave'}
    
    print("Plotting Sine Wave...")
    splot(struct1, zero=False)
    
    print("Overplotting Cosine Wave...")
    # Note: In this simple script, plt.show() blocks, so overplot logic 
    # requires keeping the figure open or using interactive mode.
    # For this test, we'll just run splot again to show it works in isolation.
    # To truly test overplot, we'd need to pass the axes object or use plt.gca()
    
    # Simulating overplot by calling plot then oplot in same context if possible
    plt.figure()
    plt.plot(x, y1, 'k', label='Sine')
    splot(struct2, oplot=True, color=2) # Should plot in red/color
    plt.legend()
    plt.show()
