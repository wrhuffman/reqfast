def save_txt(content, filename):
    """
    Save the given content to a text file.

    Args:
        filename (str): The name of the file to save to.
        content (str): The content to write to the file.
    """
    with open(filename, "w") as file:
        file.write(content)
    print(f"Text saved to {filename}.")


def load_txt(filename):
    """
    Read the contents of a text file.

    Args:
        filename (str): The name of the file to read from.

    Returns:
        str: The contents of the file.
    """
    try:
        with open(filename, "r") as file:
            content = file.read()
        return content
    except FileNotFoundError:
        print(f"File {filename} not found.")
        return None
