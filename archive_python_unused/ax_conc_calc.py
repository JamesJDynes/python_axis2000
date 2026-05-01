import tkinter as tk
from tkinter import ttk

class ConcentrationCalculator:
    """
    A GUI widget for calculating concentration in various units.
    This is a Python conversion of the IDL procedure AX_CONC_CALC.
    """
    def __init__(self, root):
        self.top = tk.Toplevel(root)
        self.top.title("Concentration Calculator")

        # --- Variables ---
        self.mass_var = tk.DoubleVar(value=0.0)
        self.volume_var = tk.DoubleVar(value=1.0)
        self.mw_var = tk.DoubleVar(value=100.0)
        
        self.molar_var = tk.StringVar(value="0.0 M")
        self.molal_var = tk.StringVar(value="0.0 m")
        self.g_per_l_var = tk.StringVar(value="0.0 g/L")

        # --- UI Setup ---
        main_frame = tk.Frame(self.top, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Input Frame
        input_frame = tk.LabelFrame(main_frame, text="Inputs")
        input_frame.grid(row=0, column=0, padx=5, pady=5, sticky='ew')

        tk.Label(input_frame, text="Mass (g):").grid(row=0, column=0, sticky='w', pady=2)
        tk.Entry(input_frame, textvariable=self.mass_var).grid(row=0, column=1, pady=2)

        tk.Label(input_frame, text="Volume (mL):").grid(row=1, column=0, sticky='w', pady=2)
        tk.Entry(input_frame, textvariable=self.volume_var).grid(row=1, column=1, pady=2)

        tk.Label(input_frame, text="MW (g/mol):").grid(row=2, column=0, sticky='w', pady=2)
        tk.Entry(input_frame, textvariable=self.mw_var).grid(row=2, column=1, pady=2)

        # Output Frame
        output_frame = tk.LabelFrame(main_frame, text="Outputs")
        output_frame.grid(row=1, column=0, padx=5, pady=5, sticky='ew')

        tk.Label(output_frame, text="Molar (mol/L):").grid(row=0, column=0, sticky='w', pady=2)
        tk.Label(output_frame, textvariable=self.molar_var, relief=tk.SUNKEN, width=15).grid(row=0, column=1, pady=2)

        tk.Label(output_frame, text="Molal (mol/kg):").grid(row=1, column=0, sticky='w', pady=2)
        tk.Label(output_frame, textvariable=self.molal_var, relief=tk.SUNKEN, width=15).grid(row=1, column=1, pady=2)

        tk.Label(output_frame, text="g/L:").grid(row=2, column=0, sticky='w', pady=2)
        tk.Label(output_frame, textvariable=self.g_per_l_var, relief=tk.SUNKEN, width=15).grid(row=2, column=1, pady=2)

        # Action Buttons
        button_frame = tk.Frame(main_frame)
        button_frame.grid(row=2, column=0, pady=10)
        
        tk.Button(button_frame, text="Calculate", command=self.calculate).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Dismiss", command=self.top.destroy).pack(side=tk.LEFT, padx=5)

        # Initial calculation
        self.calculate()

    def calculate(self):
        """
        Performs the concentration calculations and updates the output labels.
        """
        try:
            mass_g = self.mass_var.get()
            vol_ml = self.volume_var.get()
            mw = self.mw_var.get()

            if vol_ml <= 0 or mw <= 0:
                self.molar_var.set("Invalid Input")
                self.molal_var.set("Invalid Input")
                self.g_per_l_var.set("Invalid Input")
                return

            # --- Calculations ---
            
            # Molar (mol/L)
            vol_l = vol_ml / 1000.0
            moles = mass_g / mw
            molar = moles / vol_l
            
            # Molal (mol/kg solvent) - assuming solvent is water (density ~1 kg/L)
            # This is an approximation, as the original code does.
            vol_kg = vol_l 
            molal = moles / vol_kg
            
            # g/L
            g_per_l = mass_g / vol_l

            # --- Update UI ---
            self.molar_var.set(f"{molar:.4g} M")
            self.molal_var.set(f"{molal:.4g} m")
            self.g_per_l_var.set(f"{g_per_l:.4g} g/L")

        except (tk.TclError, ZeroDivisionError) as e:
            self.molar_var.set("Error")
            self.molal_var.set("Error")
            self.g_per_l_var.set("Error")
            print(f"Calculation error: {e}")

def ax_conc_calc(group_leader=None):
    """
    Main function to launch the concentration calculator widget.
    """
    # If called from a main app, group_leader would be the root window.
    if group_leader is None:
        # For standalone testing, create a root window.
        root = tk.Tk()
        root.withdraw() # Hide the dummy root
        app = ConcentrationCalculator(root)
        root.mainloop()
    else:
        app = ConcentrationCalculator(group_leader)

if __name__ == "__main__":
    # Test harness
    ax_conc_calc()
