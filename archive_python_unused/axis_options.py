import tkinter as tk
from tkinter import filedialog, messagebox
import os
import platform

# Import the axis_ini module to handle saving/loading configuration
try:
    import axis_ini
except ImportError:
    # Fallback if axis_ini.py is not in the same directory or path
    print("Warning: axis_ini module not found. Configuration saving/loading may not work.")
    axis_ini = None

class AxisOptionsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AXIS Defaults")
        self.root.geometry("450x400")

        # --- Variables to hold current state ---
        self.ini_file_var = tk.StringVar()
        self.source_path_var = tk.StringVar()
        self.data_path_var = tk.StringVar()
        self.print_command_var = tk.StringVar()
        self.web_cmd_var = tk.StringVar()
        self.help_cmd_var = tk.StringVar()
        self.color_table_var = tk.StringVar(value="0")
        
        self.op_sys_var = tk.StringVar(value="WIN")
        self.print_dev_var = tk.StringVar(value="PS")
        self.location_var = tk.StringVar(value="Mac")
        self.size_var = tk.StringVar(value="1.0")
        
        self.op_sys_other_var = tk.StringVar()
        self.print_dev_other_var = tk.StringVar()
        self.location_other_var = tk.StringVar()

        # --- UI Construction ---
        self.create_widgets()
        
        # Load initial values
        self.load_current_values()

    def create_widgets(self):
        # --- Operating System ---
        lbl_op_sys = tk.Label(self.root, text="Operating System")
        lbl_op_sys.place(x=14, y=5)
        
        frame_op_sys = tk.LabelFrame(self.root)
        frame_op_sys.place(x=16, y=25, width=80, height=100)
        
        tk.Radiobutton(frame_op_sys, text="WIN", variable=self.op_sys_var, value="WIN", command=self.update_op_sys_state).pack(anchor='w')
        tk.Radiobutton(frame_op_sys, text="X (unix)", variable=self.op_sys_var, value="X", command=self.update_op_sys_state).pack(anchor='w')
        tk.Radiobutton(frame_op_sys, text="Other", variable=self.op_sys_var, value="Other", command=self.update_op_sys_state).pack(anchor='w')
        
        self.entry_op_sys_other = tk.Entry(self.root, textvariable=self.op_sys_other_var, state='disabled')
        self.entry_op_sys_other.place(x=16, y=130, width=80)

        # --- INI File ---
        tk.Label(self.root, text="Default parameters file").place(x=115, y=8)
        tk.Entry(self.root, textvariable=self.ini_file_var).place(x=115, y=30, width=175)
        tk.Button(self.root, text="Browse", command=self.browse_ini).place(x=300, y=25)

        # --- Source Path ---
        tk.Label(self.root, text="AXIS Source Directory").place(x=115, y=65)
        tk.Entry(self.root, textvariable=self.source_path_var).place(x=115, y=85, width=175)
        tk.Button(self.root, text="Browse", command=self.browse_source).place(x=300, y=80)

        # --- Data Path ---
        tk.Label(self.root, text="Data Directory").place(x=115, y=120)
        tk.Entry(self.root, textvariable=self.data_path_var).place(x=115, y=140, width=175)
        tk.Button(self.root, text="Browse", command=self.browse_data).place(x=300, y=135)

        # --- Print Device ---
        tk.Label(self.root, text="Print device").place(x=15, y=160)
        frame_print_dev = tk.LabelFrame(self.root)
        frame_print_dev.place(x=16, y=180, width=80, height=100)
        
        tk.Radiobutton(frame_print_dev, text="PS", variable=self.print_dev_var, value="PS", command=self.update_print_dev_state).pack(anchor='w')
        tk.Radiobutton(frame_print_dev, text="PCL", variable=self.print_dev_var, value="PCL", command=self.update_print_dev_state).pack(anchor='w')
        tk.Radiobutton(frame_print_dev, text="Other", variable=self.print_dev_var, value="Other", command=self.update_print_dev_state).pack(anchor='w')
        
        self.entry_print_dev_other = tk.Entry(self.root, textvariable=self.print_dev_other_var, state='disabled')
        self.entry_print_dev_other.place(x=16, y=285, width=80)

        # --- Print Command ---
        tk.Label(self.root, text="Print Command").place(x=115, y=175)
        tk.Entry(self.root, textvariable=self.print_command_var).place(x=115, y=195, width=175)

        # --- Web Command ---
        tk.Label(self.root, text="Web browser command").place(x=115, y=230)
        tk.Entry(self.root, textvariable=self.web_cmd_var).place(x=115, y=250, width=175)

        # --- Help Command ---
        tk.Label(self.root, text="Help command").place(x=115, y=285)
        tk.Entry(self.root, textvariable=self.help_cmd_var).place(x=115, y=305, width=175)

        # --- Color Table ---
        tk.Label(self.root, text="Color Table").place(x=307, y=185)
        tk.Entry(self.root, textvariable=self.color_table_var, width=5).place(x=390, y=182)

        # --- Size ---
        tk.Label(self.root, text="Size").place(x=346, y=7)
        frame_size = tk.LabelFrame(self.root)
        frame_size.place(x=343, y=25, width=80, height=120)
        
        tk.Radiobutton(frame_size, text="0.75", variable=self.size_var, value="0.75").pack(anchor='w')
        tk.Radiobutton(frame_size, text="1.0", variable=self.size_var, value="1.0").pack(anchor='w')
        tk.Radiobutton(frame_size, text="1.25", variable=self.size_var, value="1.25").pack(anchor='w')
        tk.Radiobutton(frame_size, text="1.50", variable=self.size_var, value="1.50").pack(anchor='w')
        
        tk.Entry(self.root, textvariable=self.size_var, width=8).place(x=343, y=150)

        # --- Location ---
        # (Simplified placement for brevity, adjusting layout slightly)
        # In original IDL, location was bottom left.
        # Here we might need to scroll or expand window if it gets too crowded.
        # For now, placing it roughly where it fits or omitting if not critical.
        # Let's put it near the bottom left.
        
        # --- Buttons ---
        tk.Button(self.root, text="Cancel", command=self.root.destroy).place(x=307, y=265, width=100, height=30)
        tk.Button(self.root, text="Update", command=self.update_config).place(x=307, y=317, width=100, height=30)
        
        # Load Defaults Menu Button
        mb = tk.Menubutton(self.root, text="Load Defaults", relief=tk.RAISED)
        mb.menu = tk.Menu(mb, tearoff=0)
        mb["menu"] = mb.menu
        mb.menu.add_command(label="WIN", command=self.load_def_win)
        mb.menu.add_command(label="X (unix)", command=self.load_def_x)
        mb.place(x=329, y=212)

    def update_op_sys_state(self):
        if self.op_sys_var.get() == "Other":
            self.entry_op_sys_other.config(state='normal')
        else:
            self.entry_op_sys_other.config(state='disabled')

    def update_print_dev_state(self):
        if self.print_dev_var.get() == "Other":
            self.entry_print_dev_other.config(state='normal')
        else:
            self.entry_print_dev_other.config(state='disabled')

    def browse_ini(self):
        filename = filedialog.askopenfilename(filetypes=[("INI files", "*.ini"), ("All files", "*.*")])
        if filename:
            self.ini_file_var.set(filename)

    def browse_source(self):
        directory = filedialog.askdirectory()
        if directory:
            self.source_path_var.set(directory)

    def browse_data(self):
        directory = filedialog.askdirectory()
        if directory:
            self.data_path_var.set(directory)

    def load_current_values(self):
        if axis_ini:
            # This is a simplification. In a real app, we'd read the actual current config.
            # Here we just read the default INI file to populate fields.
            axis_ini.axis_ini() # Ensure config is loaded into axis_ini.AXIS_CONFIG
            config = axis_ini.AXIS_CONFIG
            
            self.ini_file_var.set("axis_win.ini" if platform.system() == "Windows" else "axis_unix.ini") # Approximation
            self.source_path_var.set(config.get('CodePath', ''))
            self.data_path_var.set(config.get('DefPath', ''))
            self.print_command_var.set(config.get('Pr_Command', ''))
            self.web_cmd_var.set(config.get('Net_command', ''))
            self.help_cmd_var.set(config.get('Help_cmd', ''))
            self.color_table_var.set(str(config.get('ColTbl', 0)))
            self.size_var.set(str(config.get('gr_scale', 1.0)))
            
            # Set Radio buttons based on config
            gr_dev = config.get('Gr_Dev', 'WIN')
            if gr_dev in ['WIN', 'X']:
                self.op_sys_var.set(gr_dev)
            else:
                self.op_sys_var.set('Other')
                self.op_sys_other_var.set(gr_dev)
                self.update_op_sys_state()

            print_dev = config.get('Print_Dev', 'PS')
            if print_dev in ['PS', 'PCL']:
                self.print_dev_var.set(print_dev)
            else:
                self.print_dev_var.set('Other')
                self.print_dev_other_var.set(print_dev)
                self.update_print_dev_state()

    def load_def_win(self):
        # Mimic Load_def_Win
        self.source_path_var.set(r'c:\axis\\')
        self.ini_file_var.set(r'c:\axis\axis.ini')
        self.print_command_var.set('copy idl.ps lpt1:')
        self.data_path_var.set(r'c:\data')
        self.color_table_var.set('0')
        self.help_cmd_var.set(r'c:\acrobat3\exchange\acroex32 axis.pdf')
        self.web_cmd_var.set(r'c:\progra~1\netscape\communicator\program\netscape')
        
        self.op_sys_var.set('WIN')
        self.print_dev_var.set('PS')
        self.size_var.set('1.0')
        self.location_var.set('Mac') # Default in IDL code
        
        self.update_op_sys_state()
        self.update_print_dev_state()

    def load_def_x(self):
        # Mimic Load_Def_X
        self.source_path_var.set('/home/bl7data/axisdir/')
        self.ini_file_var.set('/home/bl7data/axisdir/axis_als.ini')
        self.print_command_var.set('lpr -S XRAYS-1 -P 6-BL7LJ4 idl.ps')
        self.data_path_var.set('/home/bl7data/stxmdata/after6197/text')
        self.color_table_var.set('0')
        self.help_cmd_var.set('acroRd32 /home/bl7data/axisdir/axis.pdf')
        self.web_cmd_var.set('netscape')
        
        self.op_sys_var.set('X')
        self.print_dev_var.set('PS')
        self.size_var.set('1.50')
        self.location_var.set('ALS')
        
        self.update_op_sys_state()
        self.update_print_dev_state()

    def update_config(self):
        if not axis_ini:
            messagebox.showerror("Error", "axis_ini module not found. Cannot save.")
            return

        # Gather values
        config = {
            'CodePath': self.source_path_var.get(),
            'DefPath': self.data_path_var.get(),
            'Pr_Command': self.print_command_var.get(),
            'Net_command': self.web_cmd_var.get(),
            'Help_cmd': self.help_cmd_var.get(),
            'ColTbl': self.color_table_var.get(),
            'gr_scale': self.size_var.get(),
            'Print_file': 'idl.ps', # Default or add field if needed
            'BufLblFont': 'Arial*14', # Default or add field
        }
        
        # Handle Radio/Other logic
        if self.op_sys_var.get() == 'Other':
            config['Gr_Dev'] = self.op_sys_other_var.get()
        else:
            config['Gr_Dev'] = self.op_sys_var.get()
            
        if self.print_dev_var.get() == 'Other':
            config['Print_Dev'] = self.print_dev_other_var.get()
        else:
            config['Print_Dev'] = self.print_dev_var.get()
            
        config['location'] = self.location_var.get() # Simplified

        # Save
        filename = self.ini_file_var.get()
        if not filename:
            filename = None # Let axis_ini decide default
            
        saved_file = axis_ini.axis_ini(out=True, config_to_save=config, file=filename)
        
        if saved_file:
            messagebox.showinfo("Success", f"Configuration saved to {saved_file}")
            self.root.destroy()
        else:
            messagebox.showerror("Error", "Failed to save configuration.")

def axis_options():
    root = tk.Tk()
    app = AxisOptionsApp(root)
    root.mainloop()

if __name__ == "__main__":
    axis_options()
