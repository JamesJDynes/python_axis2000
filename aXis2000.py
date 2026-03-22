import tkinter as tk
from axis_app import Axis2000App

def main():
    """Main entry point for the aXis2000 application."""
    print("Initializing aXis2000...")

    root = tk.Tk()
    app = Axis2000App(root)
    root.mainloop()

if __name__ == "__main__":
    main()
