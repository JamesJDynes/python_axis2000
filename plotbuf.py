# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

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
            
            # Reset difference line artist reference and state when changing/replotting buffer
            AXIS_STATE['diff_line'] = None
            AXIS_STATE['diff_frozen'] = False
            AXIS_STATE['frozen_diff'] = None
            AXIS_STATE['cursor_ref_pos'] = None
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
                    
                    min_primary = np.nanmin(d) if len(d) > 0 else 0.0
                    max_primary = np.nanmax(d) if len(d) > 0 else 1.0
                    range_primary = max_primary - min_primary
                    if range_primary == 0:
                        range_primary = 1.0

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
                                min_s = np.nanmin(d_s) if len(d_s) > 0 else 0.0
                                max_s = np.nanmax(d_s) if len(d_s) > 0 else 1.0
                                range_s = max_s - min_s
                                if range_s == 0:
                                    range_s = 1.0
                                d_plot = ((d_s - min_s) / range_s) * range_primary + min_primary
                            
                            c_over = BUFFER_COLORS.get(buf_idx, 'blue')
                            target_ax.plot(x_s, d_plot, plot_style, label=f"Buf {buf_idx}", color=c_over)
                    target_ax.legend()
                    target_ax.set_title(f"Overplot (Primary: {buf_num})")

                # Zoom Enforcement
                xr = AXIS_STATE.get('Xrng')
                yr = AXIS_STATE.get('Yrng')
                if xr is not None and len(xr) == 2 and xr[0] != xr[1]:
                    target_ax.set_xlim(xr[0], xr[1])
                if yr is not None and len(yr) == 2 and yr[0] != yr[1]:
                    target_ax.set_ylim(yr[0], yr[1])
                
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
            s['actual_vmin'] = float(vmin)
            s['actual_vmax'] = float(vmax)
            if not is_thumbnail:
                AXIS_STATE['cmin'], AXIS_STATE['cmax'] = float(vmin), float(vmax)
                AXIS_STATE['CMin_Actual'] = float(vmin)
                AXIS_STATE['CMax_Actual'] = float(vmax)
            
            # Render the image
            cmap = AXIS_STATE.get('cmap', 'gray')
            im = target_ax.imshow(d.T, origin='lower', aspect=aspect_mode, cmap=cmap, interpolation='nearest', extent=extent, vmin=vmin, vmax=vmax)
            
            if not is_thumbnail:
                dl_title = s.get('dl', '')
                if dl_title:
                    target_ax.set_title(dl_title)

                if show_axes:
                    target_ax.set_xlabel(s.get('xl', 'X'))
                    target_ax.set_ylabel(s.get('yl', 'Y'))
                else:
                    target_ax.axis('off')
                
                # Final Geometry Enforcement
                xr = AXIS_STATE.get('Xrng')
                yr = AXIS_STATE.get('Yrng')
                
                if xr is not None and len(xr) == 2 and xr[0] != xr[1]:
                    target_ax.set_xlim(xr[0], xr[1])
                else:
                    target_ax.set_xlim(extent[0], extent[1])
                    
                if yr is not None and len(yr) == 2 and yr[0] != yr[1]:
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

                # Update sidebar CMin / CMax fields
                ent_cmin = AXIS_STATE.get('ent_cmin')
                ent_cmax = AXIS_STATE.get('ent_cmax')
                if ent_cmin and ent_cmax:
                    try:
                        ent_cmin.delete(0, tk.END)
                        fmt_min = "{:.2e}" if (abs(vmin) >= 1000 or (abs(vmin) < 0.001 and vmin != 0)) else "{:.4g}"
                        ent_cmin.insert(0, fmt_min.format(vmin))
                        
                        ent_cmax.delete(0, tk.END)
                        fmt_max = "{:.2e}" if (abs(vmax) >= 1000 or (abs(vmax) < 0.001 and vmax != 0)) else "{:.4g}"
                        ent_cmax.insert(0, fmt_max.format(vmax))
                    except Exception:
                        pass

    # Global Finish
    if is_thumbnail:
        target_ax.axis('off')
    
    target_canvas.draw()
    target_canvas.flush_events()
    
    if not is_thumbnail:
        from axis_log import log
        try: log(f"GENESIS: Buf {buf_num} center-locked ok.")
        except: pass
        app = AXIS_STATE.get('app_instance') or AXIS_STATE.get('master')
        if app and hasattr(app, '_update_profiles'):
            try: app._update_profiles()
            except: pass

def _draw_scalebar(ax, extent, s):
    x_range = abs(extent[1] - extent[0])
    if x_range <= 0: return
    
    from axis_com import detect_axis_units
    xl_str = s.get('xl', '')
    units = detect_axis_units(xl_str, x_range)
    
    # Auto-length (20% of screen)
    target_len = x_range * 0.2
    if target_len <= 0: return
    order = 10 ** np.floor(np.log10(target_len))
    norm_len = target_len / order
    if norm_len < 1.5: bar_len = 1 * order
    elif norm_len < 3.5: bar_len = 2 * order
    elif norm_len < 7.5: bar_len = 5 * order
    else: bar_len = 10 * order
    
    sb_kwargs = {'pad': 0.5, 'color': 'black', 'frameon': True, 'size_vertical': abs(extent[3]-extent[2])*0.01}
    scalebar_pos = AXIS_STATE.get('scalebar_pos')
    if scalebar_pos and isinstance(scalebar_pos, (tuple, list)) and len(scalebar_pos) == 2:
        sb_kwargs['loc'] = 'center'
        sb_kwargs['bbox_to_anchor'] = (scalebar_pos[0], scalebar_pos[1])
        sb_kwargs['bbox_transform'] = ax.transData
    else:
        sb_kwargs['loc'] = 'lower right'

    scalebar = AnchoredSizeBar(ax.transData, bar_len, f"{bar_len:.4g} {units}", **sb_kwargs)
    scalebar.patch.set_facecolor('white')
    scalebar.patch.set_alpha(0.7)
    ax.add_artist(scalebar)
