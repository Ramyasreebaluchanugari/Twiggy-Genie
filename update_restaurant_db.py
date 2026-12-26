
from backend.database import SessionLocal
from backend.models import Restaurant

# Correct descriptions from the cleaned restaurants.csv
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

db = SessionLocal()

try:
    updated = 0

    for restaurant_id, description in clean_descriptions.items():
        restaurant = (
            db.query(Restaurant)
            .filter(Restaurant.id == restaurant_id)
            .first()
        )

        if restaurant is None:
            print(f"NOT FOUND: {restaurant_id}")
            continue

        restaurant.description = description
        updated += 1

    db.commit()

    print(f"\nUpdated restaurants: {updated}")

    print("\nVerification:")
    for restaurant_id in clean_descriptions:
        restaurant = (
            db.query(Restaurant)
            .filter(Restaurant.id == restaurant_id)
            .first()
        )

        if restaurant:
            print(restaurant.id, "-", restaurant.description)

except Exception:
    db.rollback()
    raise

finally:
    db.close()
