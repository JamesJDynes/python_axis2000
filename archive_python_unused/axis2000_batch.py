import sys

# Import the main axis2000 function
# Assuming aXis2000.py is in the same directory or in the python path
try:
    from aXis2000 import axis2000
except ImportError:
    def axis2000(spin=False):
        print("Error: Could not import axis2000. Please ensure aXis2000.py is available.")

def axis2000_batch():
    """
    Batch script to start aXis2000.
    Originally used to provide keywords and options, now calls axis2000 directly.
    """
    print("Starting aXis2000 via batch script...")
    
    # Call the main function
    # You can uncomment the spin argument if desired, matching the original comment
    axis2000() # spin=True)

if __name__ == "__main__":
    axis2000_batch()
