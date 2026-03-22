import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from pca_ca_logic import PCACALogic
from spc_save import spc_save
from img_save import img_save
import os

class PCACADialog(tk.Toplevel):
    def __init__(self, parent, stack_data):
        super().__init__(parent)
        self.title("PCA and Cluster Analysis")
        self.geometry("1100x850")
        
        self.stack_data = stack_data
        self.d = stack_data['d']  # (nx, ny, nz)
        self.energies = stack_data.get('z', np.arange(self.d.shape[2]))
        self.data_label = stack_data.get('dl', 'Stack Data')  # e.g. "36a [OD]"
        
        # Print data range for diagnostics
        print(f"PCA/CA: data shape={self.d.shape}, min={self.d.min():.4f}, max={self.d.max():.4f}, mean={self.d.mean():.4f}")
        print(f"PCA/CA: data label='{self.data_label}'")
        
        # UI State
        self.current_pc = 0
        self.use_norm = tk.BooleanVar(value=True)
        self.n_clusters = tk.IntVar(value=5)
        self.n_pca_for_cluster = tk.IntVar(value=5)
        self.use_weighting = tk.BooleanVar(value=True)
        self.gamma = tk.DoubleVar(value=0.0)
        
        # Initialize Logic
        self.logic = PCACALogic(self.d, self.energies)
        
        # Detect if data is likely OD (small-ish values) vs raw counts (large values)
        d_mean = float(np.mean(self.d))
        self.is_od_data = '[OD]' in self.data_label or (d_mean > -2.0 and d_mean < 5.0)
        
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
        
        tk.Label(side_frame, text="Select Component:").pack(pady=(10, 0))
        self.pc_slider = tk.Scale(side_frame, from_=0, to=self.d.shape[2]-1, orient=tk.HORIZONTAL, command=self.on_pc_change)
        self.pc_slider.pack(fill=tk.X)
        
        self.lbl_pc_info = tk.Label(side_frame, text="PC 1: 0.00% Variance")
        self.lbl_pc_info.pack(pady=5)
        
        # Scree plot at the bottom of sidebar
        self.fig_scree = plt.Figure(figsize=(3, 3))
        self.ax_scree = self.fig_scree.add_subplot(111)
        self.canvas_scree = FigureCanvasTkAgg(self.fig_scree, master=side_frame)
        self.canvas_scree.get_tk_widget().pack(fill=tk.X, pady=10)
        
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
        
        tk.Button(side_frame, text="Save Cluster Spectra", command=self.on_save_cluster_spectra).pack(fill=tk.X, pady=5)
        tk.Button(side_frame, text="Save Cluster Map", command=self.on_save_cluster_map).pack(fill=tk.X, pady=5)
        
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
            evals, var_ratios = self.logic.calculate_pca(use_normalization=self.use_norm.get())
            self.update_scree_plot()
            self.on_pc_change(0)
            
            elbow = self.logic.get_scree_elbow()
            self.n_pca_for_cluster.set(elbow)
            messagebox.showinfo("PCA Calculated", f"PCA completed. Suggested significant components: {elbow}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to calculate PCA: {e}")

    def on_pc_change(self, val):
        self.current_pc = int(val)
        if self.logic.eigenimages is None: return
        
        # Update Eigenimage
        self.ax_eigenimg.clear()
        img = self.logic.eigenimages[:, :, self.current_pc]
        self.ax_eigenimg.imshow(img.T, origin='lower', aspect='auto', cmap='RdBu_r')
        self.ax_eigenimg.set_title(f"Eigenimage - PC {self.current_pc + 1}")
        self.canvas_eigenimg.draw()
        
        # Update Eigenvector
        self.ax_eigenvec.clear()
        vec = self.logic.eigenvecs[:, self.current_pc]
        self.ax_eigenvec.plot(self.energies, vec, 'b-')
        self.ax_eigenvec.set_title(f"Eigenvector - PC {self.current_pc + 1}")
        self.ax_eigenvec.set_xlabel("Energy (eV)")
        self.canvas_eigenvec.draw()
        
        # Update label
        var = self.logic.variance_ratios[self.current_pc] * 100
        self.lbl_pc_info.config(text=f"PC {self.current_pc + 1}: {var:.2f}% Variance")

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

    def on_calculate_clusters(self):
        try:
            nc = self.n_clusters.get()
            npc = self.n_pca_for_cluster.get()
            wg = self.use_weighting.get()
            gm = self.gamma.get()
            clmap, clspec = self.logic.calculate_clusters(nc, n_components=npc, use_weighting=wg, gamma=gm)
            
            # Update Cluster Map
            self.ax_clmap.clear()
            self.ax_clmap.imshow(clmap.T, origin='lower', aspect='auto', cmap='tab10')
            self.ax_clmap.set_title(f"Cluster Map ({nc} clusters)")
            self.canvas_clmap.draw()
            
            # Update Cluster Spectra
            self.ax_clspec.clear()
            colors = plt.cm.tab10(np.linspace(0, 1, nc))
            y_label = 'Optical Density' if self.is_od_data else 'Intensity'
            for i in range(nc):
                sp = clspec[i, :]
                self.ax_clspec.plot(self.energies, sp, color=colors[i], label=f"C{i+1}")
                print(f"  Cluster {i+1}: min={sp.min():.4f}  max={sp.max():.4f}  mean={sp.mean():.4f}")
            self.ax_clspec.set_title("Average Cluster Spectra")
            self.ax_clspec.set_xlabel("Energy (eV)")
            self.ax_clspec.set_ylabel(y_label)
            self.ax_clspec.legend(loc='upper right', fontsize='small')
            self.canvas_clspec.draw()
            
        except Exception as e:
            messagebox.showerror("Error", f"Clustering failed: {e}")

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

        # Save combined cluster map (each pixel = cluster index): <base>_cluster_map.tif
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
