import tkinter as tk

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

def blbl_upd():
    """
    Updates the buffer labels in the aXis2000 GUI.
    
    This function iterates through the buffer buttons/labels and updates their text
    to reflect the current content description stored in the global state.
    It also highlights the currently active buffer.
    """
    
    # Retrieve necessary state
    but_ids = AXIS_STATE.get('ButIDs', [])
    labels = AXIS_STATE.get('Label', [])
    cur_buf = AXIS_STATE.get('CurBuf', 0)
    
    # Ensure lists are long enough (0-9)
    if len(but_ids) < 10 or len(labels) < 10:
        print("Error: ButIDs or Label arrays are not initialized correctly.")
        return

    # Update labels for all 10 buffers
    for i in range(10):
        # Construct the label text: "Index  Description"
        # IDL: STRCOMPRESS(STRING(i)) + '  ' + Label(i)
        new_text = f"{i}  {labels[i]}"
        
        # Update the widget text
        # Assuming ButIDs contains tkinter Button or Label widgets
        widget = but_ids[i]
        if widget:
            try:
                widget.config(text=new_text)
                
                # Highlight the current buffer
                if i == cur_buf:
                    widget.config(relief=tk.SUNKEN, bg='lightblue') # Example highlight
                else:
                    widget.config(relief=tk.RAISED, bg='SystemButtonFace') # Default look
                    
            except tk.TclError:
                print(f"Warning: Widget for buffer {i} no longer exists.")

    # Reset GraphFrozen state
    AXIS_STATE['GraphFrozen'] = 0

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing blbl_upd ---")
    
    root = tk.Tk()
    root.title("Buffer Labels Test")
    
    # Setup dummy state
    AXIS_STATE['Label'] = [f"Data {i}" for i in range(10)]
    AXIS_STATE['CurBuf'] = 2
    AXIS_STATE['ButIDs'] = []
    
    # Create dummy buttons
    frame = tk.Frame(root)
    frame.pack(padx=10, pady=10)
    
    for i in range(10):
        btn = tk.Button(frame, text="Init", width=20)
        btn.pack(anchor='w')
        AXIS_STATE['ButIDs'].append(btn)
        
    # Add a button to trigger the update
    tk.Button(root, text="Update Labels", command=blbl_upd).pack(pady=10)
    
    # Run the update once immediately
    blbl_upd()
    
    print("GUI launched. Check if labels are '0 Data 0', '1 Data 1', etc.")
    print("Buffer 2 should be highlighted.")
    
    root.mainloop()
