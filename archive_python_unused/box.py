import tkinter as tk

def box(canvas, ratio=None):
    """
    Draws a rubber band box on a tkinter Canvas according to cursor motion,
    returns corners.
    
    This is a Python conversion of the IDL procedure BOX.
    
    Args:
        canvas (tk.Canvas): The canvas widget to draw on.
        ratio (float, optional): Ratio of the length of the box sides (width/height).
        
    Returns:
        tuple: (xv, yv) where xv and yv are lists of [start, end] coordinates.
               Returns None if cancelled.
    """
    
    # State variables to hold coordinates
    start_x = [None]
    start_y = [None]
    current_rect = [None]
    result = [None]
    
    # Event handlers
    def on_button_press(event):
        start_x[0] = canvas.canvasx(event.x)
        start_y[0] = canvas.canvasy(event.y)
        
        # Create initial rectangle (hidden or tiny)
        current_rect[0] = canvas.create_rectangle(
            start_x[0], start_y[0], start_x[0], start_y[0],
            outline='red', dash=(4, 4) # Rubber band style
        )

    def on_mouse_move(event):
        if start_x[0] is None: return
        
        cur_x = canvas.canvasx(event.x)
        cur_y = canvas.canvasy(event.y)
        
        dx = cur_x - start_x[0]
        dy = cur_y - start_y[0]
        
        # Enforce aspect ratio if requested
        if ratio is not None:
            if dx == 0 or dy == 0:
                dx, dy = 0, 0
            else:
                # Calculate potential dimensions
                # Option 1: Height determines width
                w_from_h = abs(dy * ratio)
                # Option 2: Width determines height
                h_from_w = abs(dx / ratio)
                
                # Select largest rectangle (matching IDL logic)
                if h_from_w > abs(dy):
                    # Width dominates, adjust height? No, IDL logic:
                    # if(ax gt abs(dx)) then dx=ax*dx/abs(dx) else dy=ay*dy/abs(dy)
                    # ax = abs(dy * ratio) -> width based on height
                    # ay = abs(dx / ratio) -> height based on width
                    
                    # Let's stick to simple logic: preserve sign of dx/dy
                    sign_x = 1 if dx > 0 else -1
                    sign_y = 1 if dy > 0 else -1
                    
                    # If we want to constrain to ratio w/h = r
                    # w = h * r
                    # If current w > h * r, we are too wide, so limit w?
                    # Or expand h?
                    
                    # IDL Logic translation:
                    ay = abs(dx / ratio) # Height derived from width
                    ax = abs(dy * ratio) # Width derived from height
                    
                    if ax > abs(dx):
                        # Height-derived width is larger than current width
                        # So expand width to match height
                        dx = ax * sign_x
                    else:
                        # Width-derived height is larger than current height
                        # So expand height to match width
                        dy = ay * sign_y

        # Update rectangle
        canvas.coords(current_rect[0], start_x[0], start_y[0], start_x[0] + dx, start_y[0] + dy)

    def on_button_release(event):
        if start_x[0] is None: return
        
        # Get final coordinates
        coords = canvas.coords(current_rect[0])
        if coords:
            x0, y0, x1, y1 = coords
            result[0] = ([x0, x1], [y0, y1])
            
            # Remove the temporary rectangle
            canvas.delete(current_rect[0])
            
        # Stop the mainloop to return control
        canvas.quit()

    # Bind events
    # Note: In a real app, you might want to unbind these later
    canvas.bind("<ButtonPress-1>", on_button_press)
    canvas.bind("<B1-Motion>", on_mouse_move)
    canvas.bind("<ButtonRelease-1>", on_button_release)
    
    # Wait for the user to interact
    # This makes the function blocking, similar to IDL's cursor procedure
    print("Click and drag on the canvas to draw a box...")
    canvas.mainloop()
    
    return result[0]

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing box ---")
    
    root = tk.Tk()
    root.title("Box Selection Test")
    
    canvas = tk.Canvas(root, width=400, height=400, bg="white")
    canvas.pack()
    
    def run_test():
        # Draw a box
        res = box(canvas)
        if res:
            xv, yv = res
            print(f"Selected Box: X={xv}, Y={yv}")
            # Draw a permanent box to show result
            canvas.create_rectangle(xv[0], yv[0], xv[1], yv[1], outline="blue", width=2)
        else:
            print("Selection cancelled.")
            
    # Button to start the test
    btn = tk.Button(root, text="Draw Box", command=run_test)
    btn.pack()
    
    root.mainloop()
