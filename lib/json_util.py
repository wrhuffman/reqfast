import json
from datetime import datetime
from uuid import UUID

# def save_json(d, file_path):
#     with open(file_path, "w") as fp:
#         json.dump(d, fp, indent=4)


# def load_json(file_path):
#     try:
#         # Open the JSON file for reading
#         with open(file_path, "r") as json_file:
#             # Load the JSON data from the file
#             data = json.load(json_file)
#             # Now 'data' contains the contents of the JSON file
#             return data
#     except FileNotFoundError:
#         print(f"File '{file_path}' not found.")
#     except json.JSONDecodeError as e:
#         print(f"Error decoding JSON: {e}")


def save_json(data, filepath):
    """
    Saves complex data structures (including nested dictionaries and lists) that
    may contain datetime values and UUID objects to a JSON file, converting
    datetime objects to ISO 8601 formatted strings and UUID objects to strings.

    Parameters:
    - data: The data to save (dict, list, etc.).
    - filepath: str - The path to the file where the JSON should be saved.
    """

    def convert_complex_types(item):
        if isinstance(item, dict):
            return {k: convert_complex_types(v) for k, v in item.items()}
        elif isinstance(item, list):
            return [convert_complex_types(v) for v in item]
        elif isinstance(item, datetime):
            return item.isoformat()
        elif isinstance(item, UUID):
            return str(item)
        else:
            return item

    converted_data = convert_complex_types(data)

    with open(filepath, "w") as json_file:
        json.dump(converted_data, json_file, indent=4)


def load_json(filepath):
    """
    Loads a JSON file into complex data structures (including nested dictionaries
    and lists), converting ISO 8601 formatted strings back into datetime objects.

    Parameters:
    - filepath: str - The path to the JSON file to load.

    Returns:
    - The loaded data with datetime objects.
    """

    def convert_to_datetimes(item):
        if isinstance(item, dict):
            return {k: convert_to_datetimes(v) for k, v in item.items()}
        elif isinstance(item, list):
            return [convert_to_datetimes(v) for v in item]
        try:
            return datetime.fromisoformat(item)
        except (TypeError, ValueError):
            return item

    with open(filepath, "r") as json_file:
        data = json.load(json_file)

    return convert_to_datetimes(data)
