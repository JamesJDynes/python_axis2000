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

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.colors import ListedColormap
from mpl_toolkits.axes_grid1.anchored_artists import AnchoredSizeBar
from pca_ca_logic import PCACALogic
from spc_save import spc_save
from img_save import img_save
import os

# Original IDL cluster color sequence from aXis2000
IDL_COLORS = [
    '#0000FF', # 1: Blue
    '#FF00FF', # 2: Magenta
    '#009600', # 3: Green
    '#FFFF00', # 4: Yellow
    '#FF0000', # 5: Red
    '#00C8FF', # 6: Sky Blue
    '#CD9700', # 7: Brown
    '#FFBB00', # 8: Gold
    '#C837FF', # 9: Purple
    '#FF7F7F', # 10: Rose
    '#70DA93', # 11: YelGrn
    '#327DFF', # 12: Cyan
    '#FF7F00', # 13: Orange
    '#33FF00', # 14: Lime
    '#000000', # 15: Black
    '#FFFFFF'  # 16: White
]
CLUSTER_CMAP = ListedColormap(IDL_COLORS)

class PCACADialog(tk.Toplevel):
    def __init__(self, parent, stack_data):
        super().__init__(parent)
        self.title("PCA and Cluster Analysis")
        self.geometry("1100x850")
        
        self.stack_data = stack_data
        self.d = stack_data['d']  # (nx, ny, nz)
        self.energies = stack_data.get('z', np.arange(self.d.shape[2]))
        self.data_label = stack_data.get('dl', 'Stack Data')  # e.g. "36a [OD]"
        
        # Spatial axes for plotting
        self.x_axis = stack_data.get('x')
        self.y_axis = stack_data.get('y')
        self.xl = stack_data.get('xl', 'X')
        self.yl = stack_data.get('yl', 'Y')
        
        self.extent = None
        if self.x_axis is not None and self.y_axis is not None:
            if len(self.x_axis) > 1 and len(self.y_axis) > 1:
                self.extent = [self.x_axis[0], self.x_axis[-1], self.y_axis[0], self.y_axis[-1]]
        
        # Print data range for diagnostics
        print(f"PCA/CA: data shape={self.d.shape}, min={self.d.min():.4f}, max={self.d.max():.4f}, mean={self.d.mean():.4f}")
        print(f"PCA/CA: data label='{self.data_label}'")
        
        # Detect if data is likely OD (small-ish values) vs raw counts (large values)
        d_mean = float(np.mean(self.d))
        self.is_od_data = '[OD]' in self.data_label or (d_mean > -2.0 and d_mean < 5.0)
        
        # UI State
        self.current_pc = 1
        self.use_norm = tk.BooleanVar(value=not self.is_od_data) # Default OFF for OD
        self.use_centering = tk.BooleanVar(value=True)
        self.use_sqrt = tk.BooleanVar(value=False)
        self.use_smooth = tk.BooleanVar(value=False)
        self.n_clusters = tk.IntVar(value=5)
        self.n_pca_for_cluster = tk.IntVar(value=5)
        self.use_weighting = tk.BooleanVar(value=True)
        self.gamma = tk.DoubleVar(value=0.0)
        self.cluster_display_mode = tk.IntVar(value=0) # 0=Combined, 1-N=Individual
        
        # Initialize Logic
        self.logic = PCACALogic(self.d, self.energies)
        
        self.create_widgets()
        
        # Perform initial PCA
        self.on_calculate_pca()

    def create_widgets(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        self.tab_pca = tk.Frame(self.notebook)
        self.tab_cluster = tk.Frame(self.notebook)
        
        self.notebook.add(self.tab_pca, text="Principal Component Analysis")
        self.notebook.add(self.tab_cluster, text="Cluster Analysis")
        
        self.setup_pca_tab()
        self.setup_cluster_tab()

    def setup_pca_tab(self):
        # Left sidebar for controls
        side_frame = tk.Frame(self.tab_pca, width=200)
        side_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        
        tk.Label(side_frame, text="PCA Controls", font=("Arial", 10, "bold")).pack(pady=5)
        
        tk.Button(side_frame, text="Recalculate PCA", command=self.on_calculate_pca).pack(fill=tk.X, pady=5)
        
        tk.Checkbutton(side_frame, text="Spectral Normalization", variable=self.use_norm).pack(anchor='w', pady=5)
        tk.Label(side_frame, text="(unit norm per pixel)", font=("Arial", 8, "italic")).pack(anchor='w', pady=(0, 5))
        
        tk.Checkbutton(side_frame, text="PCA Mean-Centering", variable=self.use_centering).pack(anchor='w', pady=5)
        tk.Label(side_frame, text="(subtract mean spectrum)", font=("Arial", 8, "italic")).pack(anchor='w', pady=(0, 5))

        tk.Label(side_frame, text="XRF Preprocessing:", font=("Arial", 10, "bold")).pack(anchor='w', pady=(10, 5))
        tk.Checkbutton(side_frame, text="Poisson Scaling (√)", variable=self.use_sqrt).pack(anchor='w', pady=2)
        tk.Checkbutton(side_frame, text="Spatial Denoising", variable=self.use_smooth).pack(anchor='w', pady=2)
        
        tk.Label(side_frame, text="Select Component:").pack(pady=(10, 0))
        self.pc_slider = tk.Scale(side_frame, from_=1, to=self.d.shape[2], orient=tk.HORIZONTAL, command=self.on_pc_change)
        self.pc_slider.pack(fill=tk.X)
        
        self.lbl_pc_info = tk.Label(side_frame, text="PC 1: 0.00% Variance")
        self.lbl_pc_info.pack(pady=5)
        
        # Scree plot at the bottom of sidebar
        self.fig_scree = plt.Figure(figsize=(3, 3))
        self.ax_scree = self.fig_scree.add_subplot(111)
        self.canvas_scree = FigureCanvasTkAgg(self.fig_scree, master=side_frame)
        self.canvas_scree.get_tk_widget().pack(fill=tk.X, pady=10)
        
        # Save Results section
        from ax_help import open_help
        tk.Label(side_frame, text="Save PCA Results", font=("Arial", 10, "bold")).pack(pady=(15, 5))
        tk.Button(side_frame, text="Save Eigenimages (PNG)", command=self.on_save_eigenimages).pack(fill=tk.X, pady=2)
        tk.Button(side_frame, text="Save Eigenvectors (CSV)", command=self.on_save_eigenvectors).pack(fill=tk.X, pady=2)
        tk.Button(side_frame, text="Save Scree Plot (PNG)", command=self.on_save_scree_plot).pack(fill=tk.X, pady=2)
        tk.Button(side_frame, text="? Help / Guide", command=lambda: open_help("pca_ca_analysis.md"), bg="#e1f5fe", font=("Arial", 9, "bold")).pack(fill=tk.X, pady=(10, 2))
        
        # Right area for plots
        plot_frame = tk.Frame(self.tab_pca)
        plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Top: Eigenimage
        self.fig_eigenimg = plt.Figure(figsize=(5, 4))
        self.ax_eigenimg = self.fig_eigenimg.add_subplot(111)
        self.canvas_eigenimg = FigureCanvasTkAgg(self.fig_eigenimg, master=plot_frame)
        self.canvas_eigenimg.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Bottom: Eigenvector
        self.fig_eigenvec = plt.Figure(figsize=(5, 3))
        self.ax_eigenvec = self.fig_eigenvec.add_subplot(111)
        self.canvas_eigenvec = FigureCanvasTkAgg(self.fig_eigenvec, master=plot_frame)
        self.canvas_eigenvec.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def setup_cluster_tab(self):
        side_frame = tk.Frame(self.tab_cluster, width=200)
        side_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        
        tk.Label(side_frame, text="Clustering Controls", font=("Arial", 10, "bold")).pack(pady=5)
        
        tk.Label(side_frame, text="Number of Clusters:").pack(pady=(10, 0))
        tk.Entry(side_frame, textvariable=self.n_clusters).pack(fill=tk.X)
        
        tk.Label(side_frame, text="PCA Components to Use:").pack(pady=(10, 0))
        tk.Entry(side_frame, textvariable=self.n_pca_for_cluster).pack(fill=tk.X)
        
        tk.Checkbutton(side_frame, text="Use Weighting", variable=self.use_weighting).pack(anchor='w', pady=(10, 0))
        
        tk.Label(side_frame, text="Component Weighting (Gamma):").pack(pady=(5, 0))
        tk.Entry(side_frame, textvariable=self.gamma).pack(fill=tk.X)
        tk.Label(side_frame, text="(0.0 = unweighted; 1.0 = heavy)", font=("Arial", 8, "italic")).pack(anchor='w', pady=(0, 5))
        
        tk.Button(side_frame, text="Calculate Clusters", command=self.on_calculate_clusters, bg="#e6e6fa").pack(fill=tk.X, pady=20)
        
        tk.Label(side_frame, text="Display Cluster (0=All):").pack(pady=(10, 0))
        self.cluster_slider = tk.Scale(side_frame, from_=0, to=1, orient=tk.HORIZONTAL, command=self.on_cluster_display_change)
        self.cluster_slider.pack(fill=tk.X)
        
        tk.Label(side_frame, text="Save Cluster Results", font=("Arial", 10, "bold")).pack(pady=(15, 5))
        tk.Button(side_frame, text="Save Cluster Spectra", command=self.on_save_cluster_spectra).pack(fill=tk.X, pady=2)
        tk.Button(side_frame, text="Save Cluster Map (Combined)", command=self.on_save_cluster_map).pack(fill=tk.X, pady=2)
        tk.Button(side_frame, text="Save Individual Clusters (PNG)", command=self.on_save_individual_pngs).pack(fill=tk.X, pady=2)
        tk.Button(side_frame, text="? Help / Guide", command=lambda: open_help("pca_ca_analysis.md", "cluster-analysis"), bg="#e1f5fe", font=("Arial", 9, "bold")).pack(fill=tk.X, pady=(10, 2))
        
        # Right area
        plot_frame = tk.Frame(self.tab_cluster)
        plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Top: Cluster Map
        self.fig_clmap = plt.Figure(figsize=(5, 4))
        self.ax_clmap = self.fig_clmap.add_subplot(111)
        self.canvas_clmap = FigureCanvasTkAgg(self.fig_clmap, master=plot_frame)
        self.canvas_clmap.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Bottom: Cluster Spectra
        self.fig_clspec = plt.Figure(figsize=(5, 3))
        self.ax_clspec = self.fig_clspec.add_subplot(111)
        self.canvas_clspec = FigureCanvasTkAgg(self.fig_clspec, master=plot_frame)
        self.canvas_clspec.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def on_calculate_pca(self):
        try:
            evals, var_ratios = self.logic.calculate_pca(
                use_normalization=self.use_norm.get(),
                mean_center=self.use_centering.get(),
                use_sqrt=self.use_sqrt.get(),
                smooth_spatial=self.use_smooth.get()
            )
            self.update_scree_plot()
            
            elbow = self.logic.get_scree_elbow()
            self.pc_slider.set(elbow)
            self.on_pc_change(elbow)
            
            messagebox.showinfo("PCA Calculated", f"PCA completed. Suggested significant components: {elbow}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to calculate PCA: {e}")

    def on_pc_change(self, val):
        self.current_pc = int(val)
        if self.logic.eigenimages is None: return
        
        idx = self.current_pc - 1
        
        # Update Eigenimage
        self.ax_eigenimg.clear()
        img = self.logic.eigenimages[:, :, idx]
        self.ax_eigenimg.imshow(img.T, origin='lower', aspect='equal', cmap='RdBu_r', extent=self.extent)
        self.ax_eigenimg.set_title(f"Eigenimage - PC {self.current_pc}")
        if self.extent:
            self.ax_eigenimg.set_xlabel(self.xl, fontsize=9)
            self.ax_eigenimg.set_ylabel(self.yl, fontsize=9)
            self._add_scale_bar(self.ax_eigenimg)
        self.canvas_eigenimg.draw()
        
        # Update Eigenvector
        self.ax_eigenvec.clear()
        vec = self.logic.eigenvecs[:, idx]
        self.ax_eigenvec.plot(self.energies, vec, 'b-')
        self.ax_eigenvec.set_title(f"Eigenvector - PC {self.current_pc}")
        self.ax_eigenvec.set_xlabel("Energy (eV)")
        self.canvas_eigenvec.draw()
        
        # Update label
        var = self.logic.variance_ratios[idx] * 100
        self.lbl_pc_info.config(text=f"PC {self.current_pc}: {var:.2f}% Variance")

    def update_scree_plot(self):
        self.ax_scree.clear()
        var = self.logic.variance_ratios
        n = min(20, len(var))
        self.ax_scree.plot(range(1, n+1), var[:n], 'ro-')
        self.ax_scree.set_yscale('log')
        self.ax_scree.set_title("Scree Plot")
        self.ax_scree.set_xlabel("Component")
        self.ax_scree.set_ylabel("Variance")
        self.canvas_scree.draw()

    def on_save_eigenimages(self):
        if self.logic.eigenimages is None:
            messagebox.showwarning("Warning", "Calculate PCA first.")
            return

        # Ask for a base path/filename (without extension)
        base_path = filedialog.asksaveasfilename(
            title="Save Eigenimages — enter base filename (e.g. sample_pca)",
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )
        if not base_path:
            return

        # Strip any extension the user typed so we manage them ourselves
        base_no_ext = os.path.splitext(base_path)[0]

        nx, ny, nz = self.logic.eigenimages.shape
        n_saved = 0

        # Save eigenimages up to current selection: <base>_eigenimage_PC1.png, _PC2.png, ...
        for i in range(self.current_pc):
            eimg = self.logic.eigenimages[:, :, i]
            data_dict = {
                't': '2d',
                'd': eimg,
                'x': np.arange(nx),
                'y': np.arange(ny),
                'xl': 'X-pixels',
                'yl': 'Y-pixels',
                'dl': f'Eigenimage PC{i+1}'
            }
            fname = f"{base_no_ext}_eigenimage_PC{i+1}.png"
            if img_save(data_dict, filename=fname, format='PNG'):
                n_saved += 1

        messagebox.showinfo("Saved", f"Saved {n_saved} eigenimages to:\n{os.path.dirname(base_path)}")

    def on_save_eigenvectors(self):
        if self.logic.eigenvecs is None:
            messagebox.showwarning("Warning", "Calculate PCA first.")
            return

        filename = filedialog.asksaveasfilename(
            title="Save Eigenvectors",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not filename:
            return

        try:
            nz_to_save = self.current_pc
            num_points = len(self.energies)
            
            # Standard aXis2000 4-line header format
            # Line 1: Type/Description
            # Line 2: Column Headers
            # Line 3: Number of points
            # Line 4: X-axis label
            header = f"% Eigenvectors (PC 1 to {nz_to_save})\n"
            header += f"% Energy  " + "  ".join([f"PC{i+1}" for i in range(nz_to_save)]) + "\n"
            header += f"% {num_points}\n"
            header += f"% Energy (eV)"
            
            # Slice eigenvectors to include only the requested components
            vecs_to_save = self.logic.eigenvecs[:, :nz_to_save]
            data_to_save = np.column_stack((self.energies, vecs_to_save))
            
            # Use double-space delimiter for maximum compatibility with loaders
            np.savetxt(filename, data_to_save, delimiter="  ", header=header, comments='', fmt="%12.6f")
            messagebox.showinfo("Saved", f"Saved {nz_to_save} eigenvectors to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save eigenvectors: {e}")

    def on_save_scree_plot(self):
        if self.logic.eigenvals is None:
            messagebox.showwarning("Warning", "Calculate PCA first.")
            return

        filename = filedialog.asksaveasfilename(
            title="Save Scree Plot as PNG",
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )
        if not filename:
            return

        try:
            self.fig_scree.savefig(filename, dpi=300, bbox_inches='tight')
            messagebox.showinfo("Saved", f"Saved scree plot to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save scree plot: {e}")

    def on_calculate_clusters(self):
        try:
            nc = self.n_clusters.get()
            npc = self.n_pca_for_cluster.get()
            wg = self.use_weighting.get()
            gm = self.gamma.get()
            sm = self.use_smooth.get()
            clmap, clspec = self.logic.calculate_clusters(nc, n_components=npc, use_weighting=wg, gamma=gm, smooth_spatial=sm)
            
            # Initial display: Combined Map (mode 0)
            self.cluster_slider.config(to=nc)
            self.cluster_slider.set(0) 
            self.on_cluster_display_change(0)
            
            self.update_spectra_plot(0)
            
        except Exception as e:
            messagebox.showerror("Error", f"Clustering failed: {e}")

    def on_cluster_display_change(self, val):
        if not self.logic.clusters_calculated: return
        mode = int(val)
        self.ax_clmap.clear()
        
        clmap = self.logic.cluster_map
        nc = self.n_clusters.get()
        total_pixels = self.logic.nx * self.logic.ny
        
        if mode == 0:
            # Combined View
            self.ax_clmap.imshow(clmap.T, origin='lower', aspect='equal', cmap=CLUSTER_CMAP, 
                                 vmin=0, vmax=len(IDL_COLORS)-1, extent=self.extent)
            self.ax_clmap.set_title(f"Combined Cluster Map ({nc} clusters)")
        else:
            # Individual Cluster View (Binary mask in cluster's color)
            cluster_idx = mode - 1
            mask = (clmap == cluster_idx).astype(np.float32)
            
            count = self.logic.cluster_sizes[cluster_idx]
            pct = (count / total_pixels) * 100
            
            # Create a simple binary colormap: background (white/transparent) and cluster color
            color = IDL_COLORS[cluster_idx % len(IDL_COLORS)]
            from matplotlib.colors import LinearSegmentedColormap
            custom_cmap = LinearSegmentedColormap.from_list("custom", ["#FFFFFF", color], N=2)
            
            self.ax_clmap.imshow(mask.T, origin='lower', aspect='equal', cmap=custom_cmap, extent=self.extent)
            self.ax_clmap.set_title(f"Cluster {mode} Map ({pct:.1f}% pixels)")
        
        if self.extent:
            self.ax_clmap.set_xlabel(self.xl, fontsize=9)
            self.ax_clmap.set_ylabel(self.yl, fontsize=9)
            self._add_scale_bar(self.ax_clmap)
            
        self.canvas_clmap.draw()
        
        # Update Spectra Plot accordingly
        self.update_spectra_plot(mode)

    def update_spectra_plot(self, mode):
        """
        Updates the spectra plot. 
        If mode == 0, shows all clusters.
        If mode > 0, shows only that cluster with padded min/max scaling.
        """
        if self.logic.cluster_spectra is None: return
        
        self.ax_clspec.clear()
        nc = self.n_clusters.get()
        y_label = 'Optical Density' if self.is_od_data else 'Intensity'
        total_pixels = self.logic.nx * self.logic.ny
        
        if mode == 0:
            # Show all spectra
            for i in range(nc):
                sp = self.logic.cluster_spectra[i, :]
                count = self.logic.cluster_sizes[i]
                pct = (count / total_pixels) * 100
                color = IDL_COLORS[i % len(IDL_COLORS)]
                self.ax_clspec.plot(self.energies, sp, color=color, label=f"C{i+1} ({pct:.1f}%)")
            self.ax_clspec.set_title("Average Cluster Spectra (Combined)")
            self.ax_clspec.legend(loc='upper right', fontsize='small')
        else:
            # Show only the selected cluster
            cluster_idx = mode - 1
            sp = self.logic.cluster_spectra[cluster_idx, :]
            count = self.logic.cluster_sizes[cluster_idx]
            pct = (count / total_pixels) * 100
            color = IDL_COLORS[cluster_idx % len(IDL_COLORS)]
            
            self.ax_clspec.plot(self.energies, sp, color=color, linewidth=2, label=f"C{mode} ({pct:.1f}%)")
            self.ax_clspec.set_title(f"Cluster {mode} Average Spectrum")
            
            # Application of padding above and below min/max
            ymin, ymax = np.min(sp), np.max(sp)
            yrange = ymax - ymin
            if yrange == 0: yrange = 0.1 # Avoid zero range
            padding = yrange * 0.1 # 10% padding
            
            self.ax_clspec.set_ylim(ymin - padding, ymax + padding)
            self.ax_clspec.legend(loc='upper right')

        self.ax_clspec.set_xlabel("Energy (eV)")
        self.ax_clspec.set_ylabel(y_label)
        self.canvas_clspec.draw()

    def on_save_cluster_spectra(self):
        if not self.logic.clusters_calculated:
            messagebox.showwarning("Warning", "Calculate clusters first.")
            return
            
        filename = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if not filename: return
        
        try:
            # We'll save as multiple Axis files or one multi-column?
            # spc_save usually takes one. Let's save a combined one if possible or just loop.
            # aXis2000 usually handles single spectra per .txt well.
            # Let's save as multi-column if the user is okay, but to match spc_save, we'll do one.
            # Alternatively, we can use a custom saving loop for multiple columns.
            
            nc = self.n_clusters.get()
            for i in range(nc):
                basename = filename.replace(".txt", f"_C{i+1}.txt")
                data_to_save = {
                    't': '1d',
                    'x': self.energies,
                    'd': self.logic.cluster_spectra[i, :],
                    'xl': 'Energy (eV)',
                    'dl': f"Cluster {i+1} Spectrum"
                }
                spc_save(data_to_save, basename, header_text=f"Cluster {i+1} Average Spectrum")
            
            messagebox.showinfo("Success", f"Saved {nc} cluster spectra.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save cluster spectra: {e}")

    def on_save_cluster_map(self):
        if self.logic.cluster_map is None:
            messagebox.showwarning("Warning", "Calculate clusters first.")
            return

        # Ask for format
        fmt = messagebox.askquestion("Save Format", "Save as PNG (display) or TIFF (data)?", icon='question', type='yesno', default='yes')
        format_to_save = 'PNG' if fmt == 'yes' else 'TIFF'
        ext = '.png' if format_to_save == 'PNG' else '.tif'

        # Ask for a base path/filename (without extension)
        base_path = filedialog.asksaveasfilename(
            title="Save Cluster Maps — enter base filename (e.g. sample_a)",
            defaultextension=ext,
            filetypes=[("PNG" if format_to_save == 'PNG' else "TIFF", f"*{ext}"), ("All files", "*.*")]
        )
        if not base_path:
            return

        # Strip any extension the user typed so we manage them ourselves
        base_no_ext = os.path.splitext(base_path)[0]

        nx, ny = self.logic.cluster_map.shape
        nc = self.n_clusters.get()
        n_saved = 0

        # Save individual binary cluster masks: <base>_cluster_1.tif, _cluster_2.tif, ...
        for i in range(nc):
            mask = (self.logic.cluster_map == i).astype(np.float32)
            data_mask = {
                't': '2d',
                'd': mask,
                'x': np.arange(nx),
                'y': np.arange(ny),
                'xl': 'X-pixels',
                'yl': 'Y-pixels',
                'dl': f'Cluster {i+1}'
            }
            fname = f"{base_no_ext}_cluster_{i+1}{ext}"
            if img_save(data_mask, filename=fname, format=format_to_save):
                n_saved += 1

        # Save combined cluster map
        if format_to_save == 'PNG':
            # Save colorful image for PNG using CLUSTER_CMAP
            clmap = self.logic.cluster_map
            # Map values (0 to nc-1) to RGBA using the colormap
            # CLUSTER_CMAP expects values mapped from 0 to 1 based on vmin/vmax
            norm_map = clmap / (len(IDL_COLORS) - 1)
            colored_map = CLUSTER_CMAP(norm_map) # Shape: (nx, ny, 4)
            
            # Transpose and flip vertically to match standard image orientation (like img_save does)
            img_to_save = np.flipud(np.transpose(colored_map, (1, 0, 2)))
            
            import matplotlib.image as mpimg
            fname_combined = f"{base_no_ext}_cluster_map.png"
            mpimg.imsave(fname_combined, img_to_save)
            n_saved += 1
        else:
            # Save as TIFF (data)
            data_combined = {
                't': '2d',
                'd': self.logic.cluster_map.astype(np.float32),
                'x': np.arange(nx),
                'y': np.arange(ny),
                'xl': 'X-pixels',
                'yl': 'Y-pixels',
                'dl': 'Cluster Map'
            }
            fname_combined = f"{base_no_ext}_cluster_map{ext}"
            if img_save(data_combined, filename=fname_combined, format=format_to_save):
                n_saved += 1

        messagebox.showinfo("Saved",
            f"Saved {n_saved} file(s):\n"
            f"  {os.path.basename(base_no_ext)}_cluster_1{ext}  ...  _cluster_{nc}{ext}\n"
            f"  {os.path.basename(base_no_ext)}_cluster_map{ext}")

    def on_save_individual_pngs(self):
        if not self.logic.clusters_calculated:
            messagebox.showwarning("Warning", "Calculate clusters first.")
            return

        # Ask for a base path/filename (without extension)
        base_path = filedialog.asksaveasfilename(
            title="Save Individual Cluster PNGs — enter base filename (e.g. sample_clusters)",
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )
        if not base_path:
            return

        base_no_ext = os.path.splitext(base_path)[0]
        nx, ny = self.logic.cluster_map.shape
        nc = self.n_clusters.get()
        n_saved = 0

        # Save individual binary cluster masks as PNG
        for i in range(nc):
            mask = (self.logic.cluster_map == i).astype(np.float32)
            data_mask = {
                't': '2d',
                'd': mask,
                'x': np.arange(nx),
                'y': np.arange(ny),
                'xl': 'X-pixels',
                'yl': 'Y-pixels',
                'dl': f'Cluster {i+1}'
            }
            fname = f"{base_no_ext}_cluster_{i+1}.png"
            if img_save(data_mask, filename=fname, format='PNG'):
                n_saved += 1

        messagebox.showinfo("Saved", f"Saved {n_saved} cluster PNGs to:\n{os.path.dirname(base_path)}")

    def _add_scale_bar(self, ax):
        """Helper to add a standard scale bar to an axes based on self.extent."""
        if not self.extent: return
        
        x_range = abs(self.extent[1] - self.extent[0])
        from axis_com import detect_axis_units
        units = detect_axis_units(self.xl, x_range)
        
        if x_range > 0:
            target_len = x_range * 0.2
            order = 10 ** np.floor(np.log10(target_len))
            norm_len = target_len / order
            if norm_len < 1.5: bar_len = 1 * order
            elif norm_len < 3.5: bar_len = 2 * order
            elif norm_len < 7.5: bar_len = 5 * order
            else: bar_len = 10 * order
            
            # y-range for scale bar height
            y_range = abs(self.extent[3] - self.extent[2])
            
            scalebar = AnchoredSizeBar(ax.transData,
                                       bar_len, 
                                       f"{bar_len:.4g} {units}", 
                                       loc='lower right', 
                                       pad=0.5,
                                       borderpad=0.5,
                                       color='black',
                                       frameon=True,
                                       size_vertical=y_range * 0.015,
                                       fontproperties={'weight': 'bold', 'size': 10})
            
            scalebar.patch.set_facecolor('white')
            scalebar.patch.set_alpha(0.7)
            ax.add_artist(scalebar)
