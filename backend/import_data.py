
import pandas as pd

from backend.database import engine, SessionLocal, Base
from backend.models import Restaurant, Dish
from backend.database_loader import load_restaurants, load_dishes


def clean_value(value):
    if pd.isna(value):
        return None
    return value


def import_dataset():

    # Create database tables
    Base.metadata.create_all(bind=engine)

    session = SessionLocal()

    try:
        restaurants = load_restaurants()
        dishes = load_dishes()

        # Import restaurants
        for _, row in restaurants.iterrows():
            restaurant = Restaurant(
                id=str(row["id"]),
                name=row["name"],
                city=row["city"],
                cuisine=row["cuisine"],
                description=clean_value(row["description"]),
                lat=clean_value(row["lat"]),
                lng=clean_value(row["lng"]),
                rating=clean_value(row["rating"]),
                open_hours=clean_value(row["open_hours"]),
                is_open=bool(row["is_open"]),
                price_band=int(row["price_band"])
            )

            session.merge(restaurant)

        # Import dishes
        for _, row in dishes.iterrows():
            dish = Dish(
                id=str(row["id"]),
                restaurant_id=str(row["restaurant_id"]),
                name=row["name"],
                veg_type=row["veg_type"],
                jain_friendly=bool(row["jain_friendly"]),
                spice_level=int(row["spice_level"]),
                allergens=clean_value(row["allergens"]),
                price=int(row["price"]),
                prep_minutes=int(row["prep_minutes"]),
                rating=float(row["rating"])
            )

            session.merge(dish)

        session.commit()

        print("Dataset imported successfully!")
        print("Restaurants imported:", len(restaurants))
        print("Dishes imported:", len(dishes))

    except Exception as error:
        session.rollback()
        print("Import failed:", error)
        raise

    finally:
        session.close()


if __name__ == "__main__":
    import_dataset()
