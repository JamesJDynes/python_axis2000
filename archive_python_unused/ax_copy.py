import tkinter as tk

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# Placeholder functions for missing modules
def PlotBuf(buf_num):
    print(f"Plotting buffer {buf_num}")

def ax_copy():
    """
    Completes the copy of structure data from CurBuf to NewBuf.
    The output buffer (NewBuf) is identified by the user interaction
    that sets the NewBuf variable in the global state.
    """
    
    new_buf = AXIS_STATE.get('NewBuf', -1)
    cur_buf = AXIS_STATE.get('CurBuf', 0)
    
    if new_buf != -1:
        # Retrieve data from current buffer
        tmp = AXIS_STATE['Data'][cur_buf]
        
        if tmp is not None:
            # In Python, we need to be careful about copying mutable objects (dictionaries).
            # A shallow copy might be enough if the data arrays are not modified in place immediately,
            # but a deep copy is safer for independent buffers.
            import copy
            tmp_copy = copy.deepcopy(tmp)
            
            # Copy it to new buffer
            AXIS_STATE['Data'][new_buf] = tmp_copy
            
            # Update label
            AXIS_STATE['Label'][new_buf] = tmp_copy.get('dl', '')
            
            # Switch to new buffer
            AXIS_STATE['CurBuf'] = new_buf
            
            # Plot in new Buffer - this updates ThumbNails and buffer labels
            PlotBuf(new_buf)
            
        # Reset UI prompt
        uprompt = AXIS_STATE.get('Uprompt')
        if uprompt:
            try:
                if isinstance(uprompt, tk.Text):
                    uprompt.delete('1.0', tk.END)
                    uprompt.insert(tk.END, ' ')
                elif isinstance(uprompt, tk.Entry):
                    uprompt.delete(0, tk.END)
            except:
                pass
        
        # Reset copy flag
        AXIS_STATE['copy_flag'] = 0

if __name__ == "__main__":
    # Test harness
    print("--- Testing ax_copy ---")
    
    # Setup dummy state
    AXIS_STATE['CurBuf'] = 1
    AXIS_STATE['NewBuf'] = 2
    AXIS_STATE['Data'][1] = {'t': '1d', 'd': [1, 2, 3], 'dl': 'Source Data'}
    AXIS_STATE['Data'][2] = None
    
    print(f"Before copy: Buffer 2 is {AXIS_STATE['Data'][2]}")
    
    ax_copy()
    
    print(f"After copy: Buffer 2 is {AXIS_STATE['Data'][2]}")
    print(f"Current Buffer is now: {AXIS_STATE['CurBuf']}")
