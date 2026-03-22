import matplotlib.pyplot as plt
import matplotlib.colorbar as cbar
import numpy as np

def cbar_test():
    """
    Demonstrates creating and displaying a colorbar.
    
    This is a Python conversion of the IDL procedure cbar_test.
    It uses matplotlib to replicate the functionality of the IDL COLORBAR object.
    """
    
    # Create a figure and axes
    fig, ax = plt.subplots(figsize=(6, 6))
    
    # Hide the main axes since we are just drawing a colorbar
    ax.set_visible(False)
    
    # Create a dummy scalar mappable for the colorbar
    # This is needed because colorbars in matplotlib are usually attached to an image/plot
    cmap = plt.get_cmap('viridis') # Default colormap
    norm = plt.Normalize(vmin=0, vmax=100) # Range=[0, 100]
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])
    
    # Create the colorbar
    # Position: [left, bottom, width, height]
    # IDL: [0.7, 0.2, 0.73, 0.5] -> left=0.7, bottom=0.2, right=0.73, top=0.5
    # Width = 0.03, Height = 0.3
    cax = fig.add_axes([0.7, 0.2, 0.03, 0.3])
    
    cb = fig.colorbar(sm, cax=cax, orientation='vertical')
    
    # Set properties
    # Major=1 (ticks), Format='(I4)' (integer)
    cb.set_label('') # Title=''
    
    # Set ticks to be integers if needed, though matplotlib handles this well automatically
    # For strict I4 format emulation:
    # cb.ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):4d}'))
    
    plt.show()

if __name__ == "__main__":
    print("--- Testing cbar_test ---")
    cbar_test()
