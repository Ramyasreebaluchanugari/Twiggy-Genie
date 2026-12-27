
import pandas as pd
from pathlib import Path

from backend.database import SessionLocal
from backend.models import Restaurant, Dish

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "twiggy_genie_v1"


def clean(value):
    if pd.isna(value):
        return None
    return value


def to_bool(value):
    value = clean(value)
    if value is None:
        return False
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("true", "1", "yes", "y")


def to_int(value):
    value = clean(value)
    return int(value) if value is not None else None


def to_float(value):
    value = clean(value)
    return float(value) if value is not None else None


def load_dataset_to_db():
    restaurant_file = DATASET_DIR / "restaurants.csv"
    dish_file = DATASET_DIR / "dishes.csv"

    if not restaurant_file.exists() or not dish_file.exists():
        raise FileNotFoundError(
            f"Dataset files not found in {DATASET_DIR}"
        )

    restaurants_df = pd.read_csv(restaurant_file)
    dishes_df = pd.read_csv(dish_file)

    db = SessionLocal()

    try:
        restaurant_count = 0
        dish_count = 0

        for row in restaurants_df.to_dict(orient="records"):
            restaurant_id = clean(row.get("id"))
            if restaurant_id is None:
                continue

            restaurant = Restaurant(
                id=str(restaurant_id),
                name=clean(row.get("name")),
                city=clean(row.get("city")),
                cuisine=clean(row.get("cuisine")),
                rating=to_float(row.get("rating")),
                address=clean(row.get("address")),
                description=clean(row.get("description")),
                lat=to_float(row.get("lat")),
                lng=to_float(row.get("lng")),
                open_hours=clean(row.get("open_hours")),
                price_band=to_int(row.get("price_band")),
                is_open=to_bool(row.get("is_open"))
            )

            db.merge(restaurant)
            restaurant_count += 1

        db.flush()

        for row in dishes_df.to_dict(orient="records"):
            dish_id = clean(row.get("id"))
            restaurant_id = clean(row.get("restaurant_id"))

            if dish_id is None or restaurant_id is None:
                continue

            dish = Dish(
                id=str(dish_id),
                restaurant_id=str(restaurant_id),
                name=clean(row.get("name")),
                price=to_float(row.get("price")),
                veg_type=clean(row.get("veg_type")),
                jain_friendly=to_bool(row.get("jain_friendly")),
                spice_level=to_int(row.get("spice_level")),
                allergens=clean(row.get("allergens")),
                prep_minutes=to_int(row.get("prep_minutes")),
                rating=to_float(row.get("rating"))
            )

            db.merge(dish)
            dish_count += 1

        db.commit()

        print("Dataset loaded successfully!")
        print("Restaurants:", restaurant_count)
        print("Dishes:", dish_count)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
