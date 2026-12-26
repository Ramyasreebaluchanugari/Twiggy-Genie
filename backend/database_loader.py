
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "twiggy_genie_v1"

def load_restaurants():
    file_path = DATASET_DIR / "restaurants.csv"
    return pd.read_csv(file_path)

def load_dishes():
    file_path = DATASET_DIR / "dishes.csv"
    return pd.read_csv(file_path)

if __name__ == "__main__":
    restaurants = load_restaurants()
    dishes = load_dishes()

    print("Restaurants loaded:", len(restaurants))
    print("Dishes loaded:", len(dishes))

    print("\nRestaurant columns:")
    print(restaurants.columns.tolist())

    print("\nDish columns:")
    print(dishes.columns.tolist())
