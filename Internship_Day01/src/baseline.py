
import pandas as pd
from pathlib import Path

# Get the project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Define the CSV file location
CSV_PATH = BASE_DIR / "data" / "fixtures" / "businesses.csv"


def main():
    try:
        # Read the CSV file
        df = pd.read_csv(CSV_PATH)

        # Display total businesses
        print("Total Businesses:", df.shape[0])

        # Display city-wise counts
        print("\nBusinesses by City:")
        print(df.groupby("city").size())

        # Display industry-wise counts
        print("\nBusinesses by Industry:")
        print(df.groupby("industry").size())

    except FileNotFoundError:
        print("Error: businesses.csv file not found.")
        print("Please check the file location.")


if __name__ == "__main__":
    main()
