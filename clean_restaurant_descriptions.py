import pandas as pd
import shutil
from pathlib import Path

file = Path(r"C:\Users\balac\dataset\twiggy_genie_dataset\restaurants.csv")
backup = file.with_name("restaurants_backup.csv")

# Preserve the original file
shutil.copy2(file, backup)

df = pd.read_csv(file)

clean_descriptions = {
    "R007": "Desserts favourites in Bengaluru, cooked fresh.",
    "R023": "Desserts favourites in Pune, cooked fresh.",
    "R041": "North Indian favourites in Pune, cooked fresh.",
    "R058": "South Indian favourites in Hyderabad, cooked fresh.",
    "R077": "Street Food favourites in Pune, cooked fresh.",
    "R096": "Seafood favourites in Chennai, cooked fresh.",
    "R111": "Desserts favourites in Delhi, cooked fresh.",
    "R118": "Healthy favourites in Hyderabad, cooked fresh."
}

for restaurant_id, description in clean_descriptions.items():
    df.loc[df["id"] == restaurant_id, "description"] = description

df.to_csv(file, index=False, encoding="utf-8")

print("Descriptions cleaned:", len(clean_descriptions))
print("Backup saved:", backup)
print("Total restaurants:", len(df))
print("Missing descriptions:", df["description"].isna().sum())
print("\nUpdated descriptions:")
print(df[df["id"].isin(clean_descriptions)][["id", "description"]].to_string(index=False))
