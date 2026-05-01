import tkinter as tk
from tkinter import ttk

class AxDisplayPtychoNext:
    """
    A GUI widget for displaying ptychography data.
    This is a Python conversion of the IDL widget defined in ax_display_ptycho_next.pro.
    """
    def __init__(self, root):
        self.top = tk.Toplevel(root)
        self.top.title("IDL")
        self.top.geometry("620x533")

        # Main container
        self.main_frame = tk.Frame(self.top, padx=3, pady=3)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Left Column: Draw Areas ---
        # WID_DRAW_0
        self.draw0 = tk.Canvas(self.main_frame, width=261, height=224, bg='white', relief=tk.SUNKEN, borderwidth=1)
        self.draw0.place(x=32, y=26)

        # WID_DRAW_1
        self.draw1 = tk.Canvas(self.main_frame, width=261, height=224, bg='white', relief=tk.SUNKEN, borderwidth=1)
        self.draw1.place(x=32, y=278)

        # --- Right Column: Controls (WID_BASE_1) ---
        self.controls_frame = tk.Frame(self.main_frame, width=291, height=233, relief=tk.GROOVE, borderwidth=1)
        self.controls_frame.place(x=311, y=27)

        # Buttons
        self.btn_gen_bf = tk.Button(self.controls_frame, text="Generate Bright Field")
        self.btn_gen_bf.place(x=14, y=9, width=120, height=35)

        self.btn_load_bf = tk.Button(self.controls_frame, text="Load Bright Field")
        self.btn_load_bf.place(x=153, y=9, width=120, height=35)

        self.btn_sub_bg = tk.Button(self.controls_frame, text="Subtract Background")
        self.btn_sub_bg.place(x=15, y=53, width=120, height=35)

        # Radio Buttons for Long/Short (WID_BASE_2 and WID_BASE_3)
        # In IDL these were separate exclusive bases. In Tkinter, we use a shared variable.
        self.exposure_var = tk.StringVar(value="long")
        
        self.rb_long = tk.Radiobutton(self.controls_frame, text="long (150 ms)", variable=self.exposure_var, value="long")
        self.rb_long.place(x=166, y=59)

        self.rb_short = tk.Radiobutton(self.controls_frame, text="short (15 ms)", variable=self.exposure_var, value="short")
        self.rb_short.place(x=163, y=90)

        self.btn_log_lin = tk.Button(self.controls_frame, text="Logarithmic / Linear")
        self.btn_log_lin.place(x=16, y=102, width=120, height=35)

        # Text Entries
        tk.Label(self.controls_frame, text="# X pixels").place(x=156, y=118)
        self.txt_x_pixels = tk.Entry(self.controls_frame)
        self.txt_x_pixels.place(x=213, y=118, width=50)

        tk.Label(self.controls_frame, text="# Y pixels").place(x=157, y=137)
        self.txt_y_pixels = tk.Entry(self.controls_frame)
        self.txt_y_pixels.place(x=212, y=137, width=50)

        # Playback Controls
        self.btn_play = tk.Button(self.controls_frame, text="Play")
        self.btn_play.place(x=16, y=165, width=65, height=35)

        self.btn_stop = tk.Button(self.controls_frame, text="Stop")
        self.btn_stop.place(x=88, y=166, width=65, height=35)

        self.btn_dismiss = tk.Button(self.controls_frame, text="Dismiss", command=self.top.destroy)
        self.btn_dismiss.place(x=210, y=181, width=65, height=35)

        # --- Bottom: Folder Info ---
        tk.Label(self.main_frame, text="Ptycho folder").place(x=41, y=0) # Adjusted Y slightly for visibility
        # In original IDL, label was at y=0 relative to something? No, relative to WID_BASE_0.
        # WID_LABEL_0 at y=18? No, y is not specified in IDL for label 0? 
        # Wait, WID_LABEL_0 is defined at the end.
        # XOFFSET=41, SCR_YSIZE=18. YOFFSET is missing in the IDL snippet provided?
        # Ah, looking closely at the IDL code:
        # WID_LABEL_0 ... VALUE='Ptycho folder' ... (YOFFSET missing in snippet?)
        # WID_TEXT_0 ... XOFFSET=116 ...
        
        # Let's place them at the bottom or top based on typical layout.
        # The draw widgets are at y=26 and y=278.
        # Let's put this at the very top or bottom.
        # Given the draw widgets start at y=26, let's put this at y=5.
        
        tk.Label(self.main_frame, text="Ptycho folder").place(x=41, y=5)
        self.txt_folder = tk.Entry(self.main_frame)
        self.txt_folder.place(x=116, y=5, width=429)


def ax_display_ptycho_next(group_leader=None):
    """
    Main function to launch the widget.
    """
    if group_leader is None:
        root = tk.Tk()
        root.withdraw()
        app = AxDisplayPtychoNext(root)
        root.mainloop()
    else:
        app = AxDisplayPtychoNext(group_leader)

if __name__ == "__main__":
    ax_display_ptycho_next()
