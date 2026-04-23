# aa_writeconfig.py
# Converted from aa_writeconfig.pro

try:
    from axis_ini_save import axis_ini_save
except ImportError:
    def axis_ini_save(filename=None):
        print("Error: axis_ini_save module not found.")
        return None

def aa_writeconfig(filename=None):
    """
    Saves the current aXis2000 configuration.
    This is a wrapper around axis_ini_save, mirroring the IDL procedure aa_writeconfig.
    
    Args:
        filename (str, optional): The name of the file to save to.
    """
    print("Saving configuration via aa_writeconfig...")
    return axis_ini_save(filename=filename)

if __name__ == "__main__":
    # Test the function
    aa_writeconfig()
