import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.patheffects as path_effects
from mpl_toolkits.axes_grid1.anchored_artists import AnchoredSizeBar
import tkinter as tk
from matplotlib.ticker import ScalarFormatter

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE, BUFFER_COLORS
except ImportError:
    AXIS_STATE = {}
    BUFFER_COLORS = {}

def PlotBuf(buf_num, target_ax=None, target_canvas=None):
    """
    Plots data from a buffer, respecting display options and zoom state.
    Uses high-visibility AnchoredSizeBar with positioning support.
    """
    is_thumbnail = target_ax is not None

    try:
        s = AXIS_STATE['Data'][buf_num]
        if not is_thumbnail:
            fig = AXIS_STATE['fig_main']
            fig.clear()
            target_ax = fig.add_subplot(111)
            AXIS_STATE['ax_main'] = target_ax
            target_canvas = AXIS_STATE['canvas_main']
    except (KeyError, IndexError):
        return

    target_ax.clear()

    show_axes = AXIS_STATE.get('option_vars', {}).get('Axes', tk.BooleanVar(value=True)).get()
    show_symbols = AXIS_STATE.get('option_vars', {}).get('Symbols', tk.BooleanVar(value=False)).get()
    show_scalebar = AXIS_STATE.get('option_vars', {}).get('ScaleBar', tk.BooleanVar(value=True)).get()

    if not isinstance(s, dict):
        if not is_thumbnail:
            target_ax.set_title(f"Buffer {buf_num} (Empty)")
        target_ax.axis('off')
        target_canvas.draw()
        return

    data_type = s.get('t')
    
    color = BUFFER_COLORS.get(buf_num, 'blue')
    if buf_num == 0:
        if 'source_buf' in s:
             color = BUFFER_COLORS.get(s['source_buf'], 'black')
        else:
             color = 'black'

    if data_type == '1d':
        x, d = s.get('x', []), s.get('d', [])
        if len(d) == 0: return
        
        plot_style = 'o-' if show_symbols else '-'
        
        # Check for persistent overplot
        overplot_list = AXIS_STATE.get('overplot_list', [])
        
        # Only do persistent overplot if we are in the main axis and it's a 1D plot
        if not is_thumbnail and overplot_list:
            # Re-draw everything in the overplot list
            # The primary buffer (buf_num) should be part of the list or plotted first
            target_ax.plot(x, d, plot_style, color=color, label=f"Buf {buf_num}")
            
            for b_idx in overplot_list:
                if b_idx == buf_num: continue # Already plotted
                s_ov = AXIS_STATE['Data'][b_idx]
                if s_ov and s_ov.get('t') == '1d':
                    x_ov, d_ov = s_ov.get('x', []), s_ov.get('d', [])
                    if len(d_ov) > 0:
                        ov_color = BUFFER_COLORS.get(b_idx, 'red')
                        target_ax.plot(x_ov, d_ov, plot_style, color=ov_color, label=f"Buf {b_idx}")
            target_ax.legend(fontsize=8)
        else:
            target_ax.plot(x, d, plot_style, color=color)
        
        if not is_thumbnail:
            target_ax.set_title(s.get('dl', f'Buffer {buf_num}'))
            target_ax.set_xlabel(s.get('xl', 'X-Axis'))
            target_ax.set_ylabel(s.get('yl', 'Intensity'))
            target_ax.grid(True)
            
            # Use ScalarFormatter to control offset
            formatter = ScalarFormatter(useOffset=False)
            target_ax.yaxis.set_major_formatter(formatter)
            
            # Ensure labels fit
            try:
                target_ax.figure.tight_layout()
            except: pass
            
            xrng = AXIS_STATE.get('Xrng', [0.0, 0.0])
            yrng = AXIS_STATE.get('Yrng', [0.0, 0.0])
            if xrng[1] > xrng[0]: target_ax.set_xlim(xrng)
            if yrng[1] > yrng[0]: target_ax.set_ylim(yrng)

    elif data_type == '2d':
        d = s.get('d', np.array([[]]))
        if d.size == 0:
            if not is_thumbnail: target_ax.text(0.5, 0.5, "Empty Image", ha='center')
            target_canvas.draw()
            return

        x_axis = s.get('x', np.arange(d.shape[0]))
        y_axis = s.get('y', np.arange(d.shape[1]))
        
        if len(x_axis) > 1 and len(y_axis) > 1:
            extent = [x_axis[0], x_axis[-1], y_axis[0], y_axis[-1]]
        else:
            extent = [0, d.shape[0], 0, d.shape[1]]

        # Aspect Ratio Logic
        user_aspect = AXIS_STATE.get('AspectRatio', 'auto')
        aspect = user_aspect if not is_thumbnail else 'auto'
        
        # Color Scale Logic (Per Buffer)
        vmin = s.get('cmin')
        vmax = s.get('cmax')
        
        # If not set, use data min/max (ignoring NaNs)
        if vmin is None: vmin = np.nanmin(d)
        if vmax is None: vmax = np.nanmax(d)
        
        # Update state if not thumbnail (so GUI can read it)
        if not is_thumbnail:
            AXIS_STATE['CMin_Actual'] = vmin
            AXIS_STATE['CMax_Actual'] = vmax
        
        im = target_ax.imshow(d.T, origin='lower', aspect=aspect, cmap='gray', interpolation='nearest', extent=extent, vmin=vmin, vmax=vmax)
        
        if not is_thumbnail:
            target_ax.set_title(s.get('dl', f'Buffer {buf_num}'))
            if show_axes:
                target_ax.set_xlabel(s.get('xl', 'X-Axis'))
                target_ax.set_ylabel(s.get('yl', 'Y-Axis'))
            else:
                target_ax.axis('off')

            # Apply Zoom
            xrng = AXIS_STATE.get('Xrng', [0.0, 0.0])
            yrng = AXIS_STATE.get('Yrng', [0.0, 0.0])
            
            if xrng[1] > xrng[0]: target_ax.set_xlim(xrng)
            if yrng[1] > yrng[0]: target_ax.set_ylim(yrng)

            if show_scalebar:
                x_range = abs(extent[1] - extent[0])
                xl_str = s.get('xl', '')
                units = "pixels"
                if "(um)" in xl_str: units = "um"
                elif "(nm)" in xl_str: units = "nm"
                elif "(mm)" in xl_str: units = "mm"
                elif "um" in xl_str: units = "um"
                
                if units == "pixels" and x_range < 1000 and x_range > 0: units = "um"

                if x_range > 0:
                    target_len = x_range * 0.2
                    order = 10 ** np.floor(np.log10(target_len))
                    norm_len = target_len / order
                    if norm_len < 1.5: bar_len = 1 * order
                    elif norm_len < 3.5: bar_len = 2 * order
                    elif norm_len < 7.5: bar_len = 5 * order
                    else: bar_len = 10 * order
                    
                    scalebar_pos = AXIS_STATE.get('scalebar_pos')
                    sb_kwargs = {'loc': 'lower right', 'pad': 0.5, 'borderpad': 0.5, 'color': 'black', 'frameon': True, 'size_vertical': abs(extent[3]-extent[2])*0.015, 'fontproperties': {'weight': 'bold', 'size': 10}}
                    if scalebar_pos is not None:
                        sb_kwargs['loc'] = 'center'
                        sb_kwargs['bbox_to_anchor'] = scalebar_pos
                        sb_kwargs['bbox_transform'] = target_ax.transData

                    scalebar = AnchoredSizeBar(target_ax.transData, bar_len, f"{bar_len:.4g} {units}", **sb_kwargs)
                    scalebar.patch.set_facecolor('white')
                    scalebar.patch.set_alpha(0.7)
                    target_ax.add_artist(scalebar)

    if is_thumbnail:
        target_ax.axis('off')

    target_canvas.draw()
    if not is_thumbnail:
        print(f"Plotted buffer {buf_num}.")
