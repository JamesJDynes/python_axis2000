import pprint

def print_sysvar(sysvar):
    """
    Prints the contents of a variable, typically a dictionary representing
    a system variable structure.

    This is a Python conversion of the IDL procedure print_sysvar.

    Args:
        sysvar: The variable to print.
    """
    # Using pprint for a more readable output of dictionaries/structures
    pprint.pprint(sysvar)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing print_sysvar ---")

    # Create a sample dictionary to simulate an IDL system variable
    sample_sysvar = {
        'name': 'Test System Variable',
        'version': 1.2,
        'settings': {
            'width': 640,
            'height': 480,
            'mode': 'RGB'
        },
        'flags': [1, 0, 1, 1]
    }

    print("\nPrinting a sample structure:")
    print_sysvar(sample_sysvar)

    print("\nPrinting a simple variable:")
    print_sysvar("This is just a string.")

    print("\nTest complete.")
