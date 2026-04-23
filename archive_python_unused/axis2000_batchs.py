# Converted from axis2000_batchs.pro

# Import the main axis2000 function from the aXis2000.py file
try:
    from aXis2000 import axis2000
except ImportError:
    # Define a placeholder if the import fails, to avoid crashing
    def axis2000(directory=None, start_file=None, spin=False):
        print("Error: Could not import the 'axis2000' function.")
        print("Please ensure aXis2000.py is in the same directory or in your Python path.")

def main():
    """
    This script starts the aXis2000 application with specific hardcoded parameters,
    mimicking the behavior of the original axis2000_batchs.pro file.
    """
    print("Starting aXis2000 with specific batch parameters...")
    
    # Call the axis2000 function with the parameters from the .pro file
    axis2000(
        directory=r'c:\axis2000',
        # The original .pro file passed 'start_file', but our Python version
        # of axis2000 determines the ini file internally. We pass it along
        # in case the main function is adapted to use it.
        # start_file=r'c:\axis2000\axis.ini',
        spin=True
    )

if __name__ == "__main__":
    main()
