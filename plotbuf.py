import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.patheffects as path_effects
from mpl_toolkits.axes_grid1.anchored_artists import AnchoredSizeBar
import tkinter as tk
from matplotlib.ticker import ScalarFormatter

# Universal State
try:
    from axis_com import AXIS_STATE, BUFFER_COLORS
except ImportError:
    AXIS_STATE = {}
    BUFFER_COLORS = {}

def PlotBuf(buf_num, target_ax=None, target_canvas=None):
    """
    Plots data from a buffer.
    Protocol Genesis: Self-synchronizing render engine for absolute parity.
    """
    is_thumbnail = target_ax is not None

    try:
        s = AXIS_STATE['Data'][buf_num]
        if not is_thumbnail:
            # 1. HARD SYNC: Force the window manager to finalized borders before we plot.
            # This is the single most important line for Buffer 1 parity.
            master = AXIS_STATE.get('master')
            if master:
                try: master.update()
                except: pass
            
            fig = AXIS_STATE['fig_main']
            fig.clear()
            # Standard centered layout
            fig.subplots_adjust(left=0.15, right=0.9, bottom=0.15, top=0.9)
            target_ax = fig.add_subplot(111)
            AXIS_STATE['ax_main'] = target_ax
            target_canvas = AXIS_STATE['canvas_main']
    except (KeyError, IndexError, AttributeError):
        return

    target_ax.clear()

    # Load UI options
    opt_vars = AXIS_STATE.get('option_vars', {})
    show_axes = opt_vars.get('Axes', tk.BooleanVar(value=True)).get()
    show_symbols = opt_vars.get('Symbols', tk.BooleanVar(value=False)).get()
    show_scalebar = opt_vars.get('ScaleBar', tk.BooleanVar(value=True)).get()
    show_equal = opt_vars.get('Equal', tk.BooleanVar(value=True)).get()

    if not isinstance(s, dict):
        if not is_thumbnail: target_ax.set_title(f"Buffer {buf_num} (Empty)")
        target_ax.axis('off')
        target_canvas.draw()
        return

    data_type = s.get('t')
    color = BUFFER_COLORS.get(buf_num, 'black')
    if buf_num == 0 and 'source_buf' in s:
        color = BUFFER_COLORS.get(s['source_buf'], 'black')

    if data_type == '1d':
        x, d = s.get('x', []), s.get('d', [])
        if len(d) > 0:
            plot_style = 'o-' if show_symbols else '-'
            target_ax.plot(x, d, plot_style, color=color)
            if not is_thumbnail:
                target_ax.set_title(s.get('dl', ''))
                target_ax.set_xlabel(s.get('xl', ''))
                target_ax.set_ylabel(s.get('yl', ''))
                target_ax.grid(True)
                
                # Overplot drawing logic
                overplot_list = AXIS_STATE.get('overplot_list', [])
                overplot_configs = AXIS_STATE.get('overplot_configs', {})
                if overplot_list:
                    # Give primary line a label for the legend
                    for line in target_ax.get_lines():
                        line.set_label(f"Buf {buf_num}")
                    
                    max_primary = np.max(d) if len(d) > 0 else 1.0
                    for buf_idx in overplot_list:
                        s_over = AXIS_STATE['Data'][buf_idx]
                        if s_over and s_over.get('t') == '1d':
                            x_s = s_over['x']
                            d_s = s_over['d']
                            d_plot = d_s.copy()
                            
                            config = overplot_configs.get(buf_idx, {})
                            offset = config.get('offset', 0)
                            scale_factor = config.get('scale_factor', None)
                            rescale = config.get('rescale', False)
                            
                            if scale_factor is not None:
                                 d_min = np.min(d_s)
                                 d_range = np.max(d_s) - d_min
                                 if d_range == 0: d_range = 1
                                 d_norm = (d_s - d_min) / d_range
                                 d_plot = d_norm * scale_factor + offset
                            elif offset != 0:
                                 d_min = np.min(d_s)
                                 d_plot = d_s - d_min + offset
                            elif rescale:
                                max_s = np.max(d_s) if len(d_s) > 0 else 1.0
                                if max_s != 0:
                                    d_plot = d_s * (max_primary / max_s)
                            
                            c_over = BUFFER_COLORS.get(buf_idx, 'blue')
                            target_ax.plot(x_s, d_plot, plot_style, label=f"Buf {buf_idx}", color=c_over)
                    target_ax.legend()
                    target_ax.set_title(f"Overplot (Primary: {buf_num})")

                # Zoom Enforcement
                xr = AXIS_STATE.get('Xrng', [0.0, 0.0])
                yr = AXIS_STATE.get('Yrng', [0.0, 0.0])
                if xr != [0.0, 0.0]: target_ax.set_xlim(xr[0], xr[1])
                if yr != [0.0, 0.0]: target_ax.set_ylim(yr[0], yr[1])
                
                try: target_ax.figure.tight_layout()
                except: pass

    elif data_type == '2d':
        d = s.get('d', np.array([[0]]))
        if d.size > 0:
            # Protocol Absolute: Geometric Enforcer
            # 1. Define physical bounds
            x_axis, y_axis = s.get('x', np.arange(d.shape[0])), s.get('y', np.arange(d.shape[1]))
            extent = [x_axis[0], x_axis[-1], y_axis[0], y_axis[-1]]
            
            # 2. Calculate physical width/height
            lx = abs(extent[1] - extent[0])
            ly = abs(extent[3] - extent[2])
            data_aspect = lx / ly if ly > 0 else 1.0
            
            # PARITY LOCK: 'equal' pixels + mathematically locked box aspect
            aspect_mode = 'equal' if (show_equal and not is_thumbnail) else 'auto'
            
            vmin, vmax = s.get('cmin'), s.get('cmax')
            if vmin is None: vmin = np.nanmin(d)
            if vmax is None: vmax = np.nanmax(d)
            if not is_thumbnail: AXIS_STATE['cmin'], AXIS_STATE['cmax'] = float(vmin), float(vmax)
            
            # Render the image
            cmap = AXIS_STATE.get('cmap', 'gray')
            im = target_ax.imshow(d.T, origin='lower', aspect=aspect_mode, cmap=cmap, interpolation='nearest', extent=extent, vmin=vmin, vmax=vmax)
            
            if not is_thumbnail:
                target_ax.set_title(s.get('dl', ''))
                if show_axes:
                    target_ax.set_xlabel(s.get('xl', 'X'))
                    target_ax.set_ylabel(s.get('yl', 'Y'))
                else:
                    target_ax.axis('off')
                
                # Final Geometry Enforcement
                xr = AXIS_STATE.get('Xrng', [0.0, 0.0])
                yr = AXIS_STATE.get('Yrng', [0.0, 0.0])
                
                if xr != [0.0, 0.0]:
                    target_ax.set_xlim(xr[0], xr[1])
                else:
                    target_ax.set_xlim(extent[0], extent[1])
                    
                if yr != [0.0, 0.0]:
                    target_ax.set_ylim(yr[0], yr[1])
                else:
                    target_ax.set_ylim(extent[2], extent[3])
                
                if show_equal:
                    # Maintain centered, non-stretched proportions
                    target_ax.set_box_aspect(1.0 / data_aspect)
                    target_ax.set_aspect('equal', adjustable='box', anchor='C')
                else:
                    target_ax.set_box_aspect(None) 
                    target_ax.set_aspect('auto')
                
                # Add Scalebar if requested
                if show_scalebar:
                    _draw_scalebar(target_ax, extent, s)

    # Global Finish
    if is_thumbnail:
        target_ax.axis('off')
    
    target_canvas.draw()
    target_canvas.flush_events()
    
    if not is_thumbnail:
        from axis_log import log
        try: log(f"GENESIS: Buf {buf_num} center-locked ok.")
        except: pass

def _draw_scalebar(ax, extent, s):
    x_range = abs(extent[1] - extent[0])
    if x_range <= 0: return
    
    xl_str = s.get('xl', '')
    units = "pixels"
    if "(um)" in xl_str: units = "um"
    elif "(nm)" in xl_str: units = "nm"
    elif "(mm)" in xl_str: units = "mm"
    
    # Auto-length (20% of screen)
    target_len = x_range * 0.2
    order = 10 ** np.floor(np.log10(target_len))
    norm_len = target_len / order
    if norm_len < 1.5: bar_len = 1 * order
    elif norm_len < 3.5: bar_len = 2 * order
    elif norm_len < 7.5: bar_len = 5 * order
    else: bar_len = 10 * order
    
    sb_kwargs = {'loc': 'lower right', 'pad': 0.5, 'color': 'black', 'frameon': True, 'size_vertical': abs(extent[3]-extent[2])*0.01}
    scalebar = AnchoredSizeBar(ax.transData, bar_len, f"{bar_len:.4g} {units}", **sb_kwargs)
    scalebar.patch.set_facecolor('white')
    scalebar.patch.set_alpha(0.7)
    ax.add_artist(scalebar)
