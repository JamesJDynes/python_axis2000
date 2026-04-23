import tkinter as tk

def bx_cursor(canvas, x0=None, y0=None, nx=None, ny=None, init=False, color='red', fixed_size=False, message=False):
    """
    Emulates the operation of a variable-sized box cursor (marquee selector).
    
    This is a Python conversion of the IDL procedure BX_CURSOR.
    It swaps the Left and Middle button functionality compared to the standard box_cursor.
    
    Args:
        canvas (tk.Canvas): The canvas widget to draw on.
        x0, y0 (int, optional): Initial location of the box.
        nx, ny (int, optional): Initial size of the box.
        init (bool): If True, use provided x0, y0, nx, ny as initial parameters.
        color (str): Color of the box cursor.
        fixed_size (bool): If True, the size of the box cannot be changed.
        message (bool): If True, print instructions.
        
    Returns:
        tuple: (x0, y0, nx, ny) representing the final box parameters.
               Returns None if cancelled.
    """
    
    if message:
        print("Drag Left button near a corner to resize box.")
        print("Drag Middle (or Right) button to move box.")
        print("Press Enter or close window when done.")

    # Get canvas dimensions
    canvas.update_idletasks()
    width = canvas.winfo_width()
    height = canvas.winfo_height()
    
    # Initialize box parameters
    if not init:
        if not fixed_size:
            nx = width // 8
            ny = height // 8
        elif nx is None or ny is None:
             nx = width // 8
             ny = height // 8
             
        x0 = width // 2 - nx // 2
        y0 = height // 2 - ny // 2
    else:
        if x0 is None: x0 = 0
        if y0 is None: y0 = 0
        if nx is None: nx = width // 8
        if ny is None: ny = height // 8

    # State variables
    state = {
        'x0': x0, 'y0': y0, 'nx': nx, 'ny': ny,
        'mx0': 0, 'my0': 0, # Mouse start pos
        'x00': 0, 'y00': 0, # Box start pos
        'nx0': 0, 'ny0': 0, # Box start size
        'action': None,     # 'move' or 'resize'
        'corner': None,     # 0=TL, 1=BL, 2=BR, 3=TR (Standardized for Python)
        'rect_id': None,
        'done': False
    }

    # Draw initial box
    state['rect_id'] = canvas.create_rectangle(
        state['x0'], state['y0'], state['x0'] + state['nx'], state['y0'] + state['ny'],
        outline=color, width=2
    )

    def update_box():
        # Constrain to window
        state['x0'] = max(0, min(state['x0'], width - state['nx']))
        state['y0'] = max(0, min(state['y0'], height - state['ny']))
        
        canvas.coords(
            state['rect_id'],
            state['x0'], state['y0'],
            state['x0'] + state['nx'], state['y0'] + state['ny']
        )

    def on_button_press(event, action):
        state['mx0'] = event.x
        state['my0'] = event.y
        state['x00'] = state['x0']
        state['y00'] = state['y0']
        state['nx0'] = state['nx']
        state['ny0'] = state['ny']
        state['action'] = action
        
        if action == 'resize':
            # Find closest corner
            corners = [
                (state['x0'], state['y0']),                 # TL
                (state['x0'], state['y0'] + state['ny']),   # BL
                (state['x0'] + state['nx'], state['y0'] + state['ny']), # BR
                (state['x0'] + state['nx'], state['y0'])    # TR
            ]
            
            # Find closest
            dists = [(c[0]-event.x)**2 + (c[1]-event.y)**2 for c in corners]
            state['corner'] = dists.index(min(dists))

    def on_move(event):
        if state['action'] == 'move':
            dx = event.x - state['mx0']
            dy = event.y - state['my0']
            state['x0'] = state['x00'] + dx
            state['y0'] = state['y00'] + dy
            update_box()
            
        elif state['action'] == 'resize' and not fixed_size:
            dx = event.x - state['mx0']
            dy = event.y - state['my0']
            
            c = state['corner']
            if c == 0: # TL
                state['x0'] = state['x00'] + dx
                state['y0'] = state['y00'] + dy
                state['nx'] = state['nx0'] - dx
                state['ny'] = state['ny0'] - dy
            elif c == 1: # BL
                state['x0'] = state['x00'] + dx
                state['nx'] = state['nx0'] - dx
                state['ny'] = state['ny0'] + dy
            elif c == 2: # BR
                state['nx'] = state['nx0'] + dx
                state['ny'] = state['ny0'] + dy
            elif c == 3: # TR
                state['y0'] = state['y00'] + dy
                state['nx'] = state['nx0'] + dx
                state['ny'] = state['ny0'] - dy
                
            # Handle negative size (flip)
            if state['nx'] < 0:
                state['x0'] += state['nx']
                state['nx'] = -state['nx']
            if state['ny'] < 0:
                state['y0'] += state['ny']
                state['ny'] = -state['ny']

            update_box()

    def on_release(event):
        state['action'] = None

    def on_done(event=None):
        state['done'] = True
        canvas.quit()

    # Bindings - SWAPPED compared to box_cursor.py
    # Left click to RESIZE
    canvas.bind("<ButtonPress-1>", lambda e: on_button_press(e, 'resize'))
    canvas.bind("<B1-Motion>", on_move)
    canvas.bind("<ButtonRelease-1>", on_release)
    
    # Middle (or Right) click to MOVE
    # Binding both 2 (Middle) and 3 (Right) for convenience
    canvas.bind("<ButtonPress-2>", lambda e: on_button_press(e, 'move'))
    canvas.bind("<B2-Motion>", on_move)
    canvas.bind("<ButtonRelease-2>", on_release)
    
    canvas.bind("<ButtonPress-3>", lambda e: on_button_press(e, 'move'))
    canvas.bind("<B3-Motion>", on_move)
    canvas.bind("<ButtonRelease-3>", on_release)
    
    # Enter to finish
    canvas.bind_all("<Return>", on_done)
    
    print("Interactive mode. Press Enter to finish.")
    canvas.mainloop()
    
    # Cleanup
    canvas.delete(state['rect_id'])
    canvas.unbind_all("<Return>")
    
    return state['x0'], state['y0'], state['nx'], state['ny']

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing bx_cursor ---")
    
    root = tk.Tk()
    root.title("Box Cursor Test (Swapped Buttons)")
    
    canvas = tk.Canvas(root, width=500, height=400, bg="white")
    canvas.pack()
    
    def run_test():
        print("Starting bx_cursor...")
        res = bx_cursor(canvas, message=True, color='green')
        print(f"Result: {res}")
        
        if res:
            x0, y0, nx, ny = res
            canvas.create_rectangle(x0, y0, x0+nx, y0+ny, outline="green", width=2)
            
    btn = tk.Button(root, text="Start Box Cursor", command=run_test)
    btn.pack()
    
    root.mainloop()
