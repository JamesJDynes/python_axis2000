import tkinter as tk
import random
import os
from PIL import Image, ImageTk

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE
from ax_load_logo import ax_load_logo

# Placeholder functions for missing modules
def SetGraf(window_name):
    """Placeholder for SetGraf."""
    # print(f"Setting graphics context to: {window_name}")
    return AXIS_STATE.get(window_name)

def axis_log(message):
    print(f"LOG: {message}")

def pickfile2(**kwargs):
    from tkinter import filedialog
    return filedialog.askopenfilename(**kwargs)

def ThumbLbls(all=False):
    print("Updating thumbnail labels...")

def ax_color(noload=False):
    print("Resetting colors...")

def PlotBuf(buf_num):
    print(f"Plotting buffer {buf_num}")

def Blbl_upd():
    print("Updating buffer labels...")

def ThumbPlot(buf_num):
    print(f"Updating thumbnail for buffer {buf_num}")

def Mbuf(group=None):
    # Mock multi-buffer selection
    # In a real app, this would show a dialog
    return [1, 2] # Dummy selection

def ax_clear_oneworld():
    """Display a random logo file."""
    
    code_path = AXIS_STATE.get('codepath', '.')
    logo_dir = os.path.join(code_path, 'logo')
    
    # Pick a random logo
    nfile = random.randint(0, 36)
    filename = f"logo{nfile:03d}.png"
    logo_file = os.path.join(logo_dir, filename)
    
    if not os.path.exists(logo_file):
        axis_log('Cannot find logo file - perhaps code directory incorrect?')
        logo_file = pickfile2(title='Please select a logo file')
        if not logo_file: return

    try:
        img = Image.open(logo_file)
        
        main_img_canvas = SetGraf('MainImg')
        if main_img_canvas:
            # Resize to fit canvas
            w = main_img_canvas.winfo_width()
            h = main_img_canvas.winfo_height()
            if w <= 1: w = 360 # Default if not yet drawn
            if h <= 1: h = 360
                
            img = img.resize((w, h), Image.Resampling.LANCZOS)
            photo_img = ImageTk.PhotoImage(img)
            
            main_img_canvas.delete("all")
            main_img_canvas.create_image(0, 0, anchor=tk.NW, image=photo_img)
            main_img_canvas.image = photo_img # Keep reference
            
            # Set frontpanel flag for web links
            AXIS_STATE['frontpanel'] = 1
            
    except Exception as e:
        print(f"Error displaying logo: {e}")

def ax_clear_allworld():
    """Display rotating logo."""
    # This relies on ax_load_logo to set up the animation state
    # and the main event loop to handle the timer events.
    # Here we just trigger the load.
    
    main_img_canvas = SetGraf('MainImg')
    if main_img_canvas:
        main_img_canvas.delete("all")
        
    ax_load_logo(axis=True)
    
    # Set frontpanel flag
    AXIS_STATE['frontpanel'] = 1

def ax_clear(all_buffers=False, select=False, current=False, spin=False):
    """
    Clears one or more AXIS buffers.
    It is also used to display the AXIS logo on startup or an all-clear call.
    """
    
    # Clear plot windows
    for plot_name in ['XZPlot', 'YZPlot', 'MainImg']:
        canvas = SetGraf(plot_name)
        if canvas:
            canvas.delete("all")
            
    # Reset background color (conceptually)
    # !p.background = ax_white_color_index 

    if all_buffers:
        # Clear all data buffers
        for i in range(10):
            AXIS_STATE['Data'][i] = None
            AXIS_STATE['Label'][i] = 'empty'
            
        AXIS_STATE['Label'][0] = 'working buffer'
        AXIS_STATE['BufStat'] = [0] * 10
        
        ThumbLbls(all=True)
        ax_color()
        
        AXIS_STATE['CurBuf'] = 1
        PlotBuf(1)
        AXIS_STATE['First_Plot'] = 1
        AXIS_STATE['BufStat'][1] = 1
        
        # Update UI (BufButs, Uprompt)
        # In Tkinter, we'd update the widgets directly or via state listeners
        uprompt = AXIS_STATE.get('Uprompt')
        if uprompt:
            try:
                uprompt.delete('1.0', tk.END)
                uprompt.insert(tk.END, f"Welcome to AXIS.\nVersion {AXIS_STATE.get('axis_ver', 'Unknown')}\n")
            except: pass

        # Display Logo
        if AXIS_STATE.get('AxSpin', 0) == 1:
            ax_clear_allworld()
        else:
            ax_clear_oneworld()
        return

    if select:
        bt = Mbuf(group=AXIS_STATE.get('Axis_ID'))
        if bt and bt[0] != -1:
            for buf_idx in bt:
                AXIS_STATE['Data'][buf_idx] = None
                AXIS_STATE['Label'][buf_idx] = 'empty'
                Blbl_upd()
                ThumbPlot(buf_idx)
            
            if len(bt) == 10: # All selected
                if AXIS_STATE.get('AxSpin', 0) == 1:
                    ax_clear_allworld()
                else:
                    ax_clear_oneworld()
            else:
                ax_color()
                PlotBuf(AXIS_STATE['CurBuf'])
                uprompt = AXIS_STATE.get('Uprompt')
                if uprompt:
                    try: uprompt.delete('1.0', tk.END)
                    except: pass

    if current:
        cur_buf = AXIS_STATE['CurBuf']
        AXIS_STATE['Data'][cur_buf] = None
        ax_color()
        AXIS_STATE['Label'][cur_buf] = 'empty'
        PlotBuf(cur_buf)
        uprompt = AXIS_STATE.get('Uprompt')
        if uprompt:
            try: uprompt.delete('1.0', tk.END)
            except: pass

    if AXIS_STATE.get('thumb_plot', 0) == 1:
        ThumbLbls(all=True)
        AXIS_STATE['BufStat'] = [0] * 10
        AXIS_STATE['BufStat'][AXIS_STATE['CurBuf']] = 1

    ax_color(noload=True)

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.title("ax_clear Test")
    
    # Setup dummy state and widgets
    canvas = tk.Canvas(root, width=360, height=360, bg='white')
    canvas.pack()
    AXIS_STATE['MainImg'] = canvas
    
    # Set codepath for logo loading (assuming run from project root)
    AXIS_STATE['codepath'] = os.path.dirname(os.path.abspath(__file__))
    
    tk.Button(root, text="Clear All (Static Logo)", command=lambda: ax_clear(all_buffers=True)).pack()
    
    # To test spinning logo, we need to set AxSpin
    def test_spin():
        AXIS_STATE['AxSpin'] = 1
        ax_clear(all_buffers=True)
        
    tk.Button(root, text="Clear All (Spinning Logo)", command=test_spin).pack()
    
    root.mainloop()
