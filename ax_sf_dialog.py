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
from tkinter import ttk, messagebox
import numpy as np
import os
from sf import sf, sf_init, SF_STATE
from axis_com import AXIS_STATE
from plotbuf import PlotBuf
from axis_log import log

class ScatteringFactorsDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Calculate X-ray parameters (SF)")
        self.geometry("480x550")
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()

        # Initialize SF logic
        self.app_dir = os.path.dirname(os.path.abspath(__file__))
        sf_init(self.app_dir)

        self.create_widgets()
        self.load_defaults()
        
        # Bind Enter key to calculate
        self.bind('<Return>', lambda e: self.calculate())

    def create_widgets(self):
        # Use a style for the calculate button to make it stand out
        style = ttk.Style()
        style.configure("BigBold.TButton", font=("Arial", 12, "bold"), padding=10)
        style.configure("Header.TLabel", font=("Arial", 10, "bold"))

        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Material Section ---
        ttk.Label(main_frame, text="Material (Formula, e.g., H2O):", style="Header.TLabel").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.ent_material = ttk.Entry(main_frame, width=30, font=("Arial", 10))
        self.ent_material.grid(row=0, column=1, sticky=tk.W, pady=5, padx=5)

        ttk.Label(main_frame, text="Density (g/cm³):", style="Header.TLabel").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.ent_density = ttk.Entry(main_frame, width=15, font=("Arial", 10))
        self.ent_density.grid(row=1, column=1, sticky=tk.W, pady=5, padx=5)

        # --- Parameters Section ---
        ttk.Label(main_frame, text="Thickness (µm):", style="Header.TLabel").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.ent_thickness = ttk.Entry(main_frame, width=15, font=("Arial", 10))
        self.ent_thickness.grid(row=2, column=1, sticky=tk.W, pady=5, padx=5)

        # --- Energy Section ---
        energy_frame = ttk.LabelFrame(main_frame, text="Energy Range (eV)", padding="15")
        energy_frame.grid(row=4, column=0, columnspan=2, sticky="ew", pady=15)

        ttk.Label(energy_frame, text="Start:").grid(row=0, column=0, sticky=tk.W)
        self.ent_e_start = ttk.Entry(energy_frame, width=10)
        self.ent_e_start.grid(row=0, column=1, sticky=tk.W, padx=5)

        ttk.Label(energy_frame, text="End:").grid(row=0, column=2, sticky=tk.W)
        self.ent_e_end = ttk.Entry(energy_frame, width=10)
        self.ent_e_end.grid(row=0, column=3, sticky=tk.W, padx=5)

        ttk.Label(energy_frame, text="Step:").grid(row=0, column=4, sticky=tk.W)
        self.ent_e_step = ttk.Entry(energy_frame, width=10)
        self.ent_e_step.grid(row=0, column=5, sticky=tk.W, padx=5)

        # --- Result Type Section ---
        ttk.Label(main_frame, text="Calculate Type:", style="Header.TLabel").grid(row=5, column=0, sticky=tk.W, pady=10)
        self.result_type = tk.StringVar(value="Mass Absorption (mu)")
        types = [
            ("Mass Absorption (mu)", "mu"),
            ("Linear Absorption (mu_l)", "mu_l"),
            ("Atomic Absorption (mu_a)", "mu_a"),
            ("Transmission", "trans"),
            ("Optical Density (1-T)", "od1t"),
            ("Optical Density (mu*t)", "od"),
            ("Refractive Index (delta)", "delta"),
            ("Refractive Index (beta)", "beta"),
            ("f1", "f1"),
            ("f2", "f2")
        ]
        self.combo_type = ttk.Combobox(main_frame, textvariable=self.result_type, width=35, values=[t[0] for t in types], state="readonly", font=("Arial", 10))
        self.combo_type.grid(row=5, column=1, sticky=tk.W, pady=10, padx=5)
        self.type_map = {t[0]: t[1] for t in types}

        # --- Buttons ---
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=25)

        self.btn_calc = ttk.Button(btn_frame, text=" CALCULATE & PLOT ", style="BigBold.TButton", command=self.calculate)
        self.btn_calc.pack(side=tk.LEFT, padx=15)

        self.btn_close = ttk.Button(btn_frame, text="Close", command=self.destroy)
        self.btn_close.pack(side=tk.LEFT, padx=15)

        # Status area
        ttk.Label(main_frame, text="Status/Log:").grid(row=7, column=0, sticky=tk.W)
        self.status_text = tk.Text(main_frame, height=4, width=54, font=("Consolas", 9), wrap=tk.WORD, bg="#f0f0f0")
        self.status_text.grid(row=8, column=0, columnspan=2, pady=5, sticky="ew")
        self.status_text.config(state=tk.DISABLED)

    def load_defaults(self):
        self.ent_material.insert(0, "H2O")
        self.ent_density.insert(0, "1.0")
        self.ent_thickness.insert(0, "0.001")
        self.ent_e_start.insert(0, "250")
        self.ent_e_end.insert(0, "1000.0")
        self.ent_e_step.insert(0, "1.0")
        self.combo_type.current(4)

    def log_status(self, msg):
        self.status_text.config(state=tk.NORMAL)
        self.status_text.insert(tk.END, msg + "\n")
        self.status_text.see(tk.END)
        self.status_text.config(state=tk.DISABLED)

    def calculate(self):
        material = self.ent_material.get().strip()
        if not material:
            messagebox.showerror("Error", "Material formula is required.")
            return

        try:
            density = float(self.ent_density.get())
            thickness = float(self.ent_thickness.get())
            e_start = float(self.ent_e_start.get())
            e_end = float(self.ent_e_end.get())
            e_step = float(self.ent_e_step.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid numeric parameters. Please check Density, Thickness, and Energy values.")
            return

        if e_step <= 0:
            messagebox.showerror("Error", "Energy step must be positive.")
            return

        energy = np.arange(e_start, e_end + e_step, e_step)
        res_label = self.combo_type.get()
        res_key = self.type_map[res_label]

        self.log_status(f"Calculating {res_label} for {material}...")

        try:
            # Call SF logic
            result = sf(material, abscissa=energy, result_type=res_key, 
                        density=density, thickness=thickness, angle=0, 
                        sf_dir=self.app_dir)
            
            if result is None:
                self.log_status(f"Calculation failed for '{material}'. Check element symbols and database files.")
                return

            # Header formatting
            header = f"{material} (d={density}g/cc, t={thickness}µm)"
            if abs(thickness - 0.001) < 1e-9:
                header = f"SF {material} OD1 (d={density}g/cc, t={thickness}µm)"
            
            # Store in buffer 0
            spec_data = {
                't': '1d',
                'x': energy,
                'd': result,
                'xl': 'Energy (eV)',
                'yl': res_label,
                'dl': header
            }
            
            AXIS_STATE['Data'][0] = spec_data
            AXIS_STATE['Label'][0] = f" 0  {spec_data['dl']}"
            AXIS_STATE['CurBuf'] = 0
            
            # Update main app
            try:
                # We need to find the main application instance. 
                # self.master should be Axis2000App if called from mixin.
                app = self.master
                if hasattr(app, '_update_buffer_labels'):
                    app._update_buffer_labels()
                    app._update_thumbnails()
                elif hasattr(app, 'axis_app'):
                    app.axis_app._update_buffer_labels()
                    app.axis_app._update_thumbnails()
            except Exception as e:
                log(f"UI Update failed: {e}")

            PlotBuf(0)
            log(f"Calculated SF for {material} -> Result in Buffer 0")
            self.log_status("Success! Result loaded into Buffer 0.")

        except Exception as e:
            self.log_status(f"Error: {str(e)}")
            messagebox.showerror("Error", f"Calculation failed: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    # Mocking for standalone test
    class MockApp:
        def _update_buffer_labels(self): pass
        def _update_thumbnails(self): pass
    root.axis_app = MockApp()
    
    dlg = ScatteringFactorsDialog(root)
    root.mainloop()
