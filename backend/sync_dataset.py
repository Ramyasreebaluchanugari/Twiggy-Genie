
import csv
import sqlite3
from pathlib import Path

from backend.database import SessionLocal, engine
from backend.models import Restaurant, Dish

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "twiggy_genie_v1"
DB_PATH = BASE_DIR / "twiggy_genie.db"


def add_missing_columns():
    conn = sqlite3.connect(DB_PATH)

    migrations = {
        "restaurants": {
            "description": "TEXT",
            "lat": "REAL",
            "lng": "REAL",
            "open_hours": "TEXT",
            "price_band": "INTEGER",
        },
        "dishes": {
            "prep_minutes": "INTEGER",
            "rating": "REAL",
        },
    }

    for table, columns in migrations.items():
        existing = {
            row[1] for row in conn.execute(f"PRAGMA table_info({table})")
        }

        for column, data_type in columns.items():
            if column not in existing:
                conn.execute(
                    f"ALTER TABLE {table} ADD COLUMN {column} {data_type}"
                )
                print(f"Added {table}.{column}")

    conn.commit()
    conn.close()


def to_bool(value):
    return str(value).strip().lower() in ("true", "1", "yes")


def to_float(value):
    return float(value) if value not in (None, "") else None


def to_int(value):
    return int(float(value)) if value not in (None, "") else None


def import_dataset():
    db = SessionLocal()

    try:
        restaurant_file = DATASET_DIR / "restaurants.csv"
        dish_file = DATASET_DIR / "dishes.csv"

        with open(restaurant_file, newline="", encoding="utf-8-sig") as file:
            for row in csv.DictReader(file):
                obj = db.get(Restaurant, row["id"])

                if obj is None:
                    obj = Restaurant(id=row["id"])
                    db.add(obj)

                obj.name = row["name"]
                obj.city = row["city"]
                obj.cuisine = row["cuisine"]
                obj.rating = to_float(row.get("rating"))
                obj.description = row.get("description") or None
                obj.lat = to_float(row.get("lat"))
                obj.lng = to_float(row.get("lng"))
                obj.open_hours = row.get("open_hours") or None
                obj.price_band = to_int(row.get("price_band"))
                obj.is_open = to_bool(row.get("is_open"))

        db.commit()
        print("Restaurant import complete.")

        with open(dish_file, newline="", encoding="utf-8-sig") as file:
            for row in csv.DictReader(file):
                obj = db.get(Dish, row["id"])

                if obj is None:
                    obj = Dish(id=row["id"])
                    db.add(obj)

                obj.restaurant_id = row["restaurant_id"]
                obj.name = row["name"]
                obj.price = to_float(row.get("price"))
                obj.veg_type = row.get("veg_type")
                obj.jain_friendly = to_bool(row.get("jain_friendly"))
                obj.spice_level = to_int(row.get("spice_level"))
                obj.allergens = row.get("allergens") or None
                obj.prep_minutes = to_int(row.get("prep_minutes"))
                obj.rating = to_float(row.get("rating"))

        db.commit()
        print("Dish import complete.")

        print("Restaurants in database:", db.query(Restaurant).count())
        print("Dishes in database:", db.query(Dish).count())

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    add_missing_columns()
    Base = None
    import_dataset()
