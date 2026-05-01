import tkinter as tk
import time

class Meter:
    """
    A simple progress meter widget.
    This is a Python conversion of the IDL widget defined in meter.pro.
    """
    def __init__(self, parent, title='Progress'):
        """
        Initializes the meter widget.

        :param parent: The parent tkinter window or frame.
        :param title: The title for the meter window.
        """
        self.top = tk.Toplevel(parent)
        self.top.title(title)
        
        # Set initial size
        self.top.geometry("300x50")
        
        # Create a canvas to draw the progress bar on
        self.canvas = tk.Canvas(self.top, height=20, bg='white', relief=tk.SUNKEN, borderwidth=1)
        self.canvas.pack(fill=tk.X, padx=5, pady=5)
        
        # The progress bar will be a rectangle on the canvas
        self.progress_rect = self.canvas.create_rectangle(0, 0, 0, 20, fill='blue', outline='blue')
        
        self.top.update()

    def update(self, value):
        """
        Updates the progress meter.

        :param value: A float between 0.0 and 1.0 representing the progress.
        """
        if not (0.0 <= value <= 1.0):
            print("Warning: Meter value must be between 0.0 and 1.0")
            value = max(0.0, min(1.0, value))
            
        canvas_width = self.canvas.winfo_width()
        
        # Calculate the new width of the progress rectangle
        new_width = canvas_width * value
        
        # Update the coordinates of the rectangle
        self.canvas.coords(self.progress_rect, 0, 0, new_width, 20)
        
        # Force the UI to update immediately
        self.top.update_idletasks()

    def destroy(self):
        """Closes the meter window."""
        self.top.destroy()

def meter_test():
    """
    A test function to demonstrate the Meter widget.
    """
    root = tk.Tk()
    root.withdraw() # Hide the main window
    
    # Create the meter
    progress_meter = Meter(root, title="Processing...")
    
    # Simulate a task
    print("Starting simulated task...")
    total_steps = 100
    for i in range(total_steps + 1):
        progress = i / total_steps
        progress_meter.update(progress)
        time.sleep(0.05) # Simulate work being done
        
    print("Task complete.")
    
    # Close the meter after a short delay
    root.after(1000, progress_meter.destroy)
    
    # In a real app, you might not call root.mainloop() if it's already running.
    # But for a standalone test, it's needed.
    # root.mainloop() # This would block here. The after() call handles the close.

if __name__ == "__main__":
    meter_test()
