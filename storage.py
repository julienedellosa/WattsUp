
# ==========================================
# HOUSEHOLD ELECTRICITY BILL & LOAD ANALYZER
# STORAGE MODULE
# ==========================================

import json
import os

# Get the folder where this Python file is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# JSON file location
FILE_PATH = os.path.join(BASE_DIR, "appliances.json")


# SAVE APPLIANCES
def save_appliances(appliances):

    try:
        with open(FILE_PATH, "w", encoding="utf-8") as file:
            json.dump(appliances, file, indent=4)

        print("\nAppliance data saved successfully!")
        print("File location:", FILE_PATH)

    except OSError as error:
        print("\nError saving data:", error)


# LOAD APPLIANCES
def load_appliances():

    if os.path.exists(FILE_PATH):

        try:
            with open(FILE_PATH, "r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, list):
                print("\nAppliance data loaded successfully!")
                return data

            print("\nInvalid JSON data format.")

        except (json.JSONDecodeError, OSError) as error:
            print("\nError loading data:", error)

    return None
