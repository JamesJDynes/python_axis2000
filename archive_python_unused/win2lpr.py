import matplotlib.pyplot as plt
import os
import sys
import subprocess
import tempfile

def win2lpr(fig=None, noprint=False, **kwargs):
    """
    Saves the current figure to a temporary file and sends it to the printer.

    This is a Python conversion of the IDL procedure WIN2LPR.
    It uses PDF as a modern alternative to PostScript.

    Args:
        fig (matplotlib.figure.Figure, optional): The figure to print. 
                                                  If None, the current figure is used.
        noprint (bool): If True, do not actually send the print command.
    """
    if fig is None:
        fig = plt.gcf()

    # Create a temporary file
    # We use a PDF file as a modern, high-quality alternative to PostScript
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        temp_filename = tmp.name
    
    try:
        # Save the figure to the temporary file
        fig.savefig(temp_filename, format='pdf')
        print(f"Figure saved to temporary file: {temp_filename}")

        # Determine the print command based on the OS
        if sys.platform.startswith('win'):
            # On Windows, 'print' command can be used, but it's tricky.
            # A common approach is to use 'start /min print ...'
            # Or rely on a configured PDF reader's print verb.
            # For simplicity, we'll use a command that works if a default
            # PDF viewer with printing support is set up.
            # Note: This might open the print dialog.
            print_command = ['cmd', '/c', 'start', '/min', '""', '/B', temp_filename]
            # A more direct but less user-friendly way might be:
            # print_command = ['print', '/D:YourPrinterName', temp_filename]
        elif sys.platform.startswith('darwin'): # macOS
            print_command = ['lpr', temp_filename]
        else: # Linux and other Unix-like
            print_command = ['lpr', temp_filename]

        if not noprint:
            print(f"Executing print command: {' '.join(print_command)}")
            # Execute the print command
            subprocess.run(print_command, check=True)
            print("Print command sent.")
        else:
            print(f"Print command (not executed): {' '.join(print_command)}")

    except FileNotFoundError:
        print("Error: 'lpr' or other print command not found. Is your printing system configured?")
    except subprocess.CalledProcessError as e:
        print(f"Error during printing: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        # Clean up the temporary file
        if os.path.exists(temp_filename):
            os.remove(temp_filename)
            print(f"Temporary file deleted: {temp_filename}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing win2lpr ---")

    # Create a sample plot
    fig, ax = plt.subplots()
    ax.plot([1, 2, 3], [4, 5, 6])
    ax.set_title("Test Plot for Printing")

    # Run the function with noprint=True to avoid actual printing
    print("\nSimulating print job...")
    win2lpr(fig=fig, noprint=True)

    print("\nTest complete.")
    # Close the plot window created for the test
    plt.close(fig)
