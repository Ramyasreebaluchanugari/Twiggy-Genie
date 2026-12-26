import pandas as pd
import json
import shutil
from pathlib import Path

folder = Path(r"C:\Users\balac\dataset\twiggy_genie_dataset")
csv_file = folder / "restaurants.csv"
json_file = folder / "restaurants.json"
backup_file = folder / "restaurants_json_backup.json"

# Backup JSON before changing it
shutil.copy2(json_file, backup_file)

# Read cleaned CSV
df = pd.read_csv(csv_file)
description_map = dict(zip(df["id"], df["description"]))

# Read JSON
with open(json_file, "r", encoding="utf-8") as f:
    restaurants = json.load(f)

# Update descriptions using restaurant IDs
for restaurant in restaurants:
    if restaurant["id"] in description_map:
        restaurant["description"] = description_map[restaurant["id"]]

# Save updated JSON
with open(json_file, "w", encoding="utf-8") as f:
    json.dump(restaurants, f, indent=4, ensure_ascii=False)

print("JSON descriptions synchronized successfully.")
print("Total JSON restaurants:", len(restaurants))
print("JSON backup:", backup_file)
