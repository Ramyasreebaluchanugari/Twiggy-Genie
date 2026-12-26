
from backend.database import SessionLocal
from backend.models import Restaurant, Dish

db = SessionLocal()

try:
    print("TOTAL RESTAURANTS:", db.query(Restaurant).count())
    print("TOTAL DISHES:", db.query(Dish).count())

    print("\nRESTAURANT ADDRESS CHECK:")
    restaurants = db.query(Restaurant).limit(5).all()
    for r in restaurants:
        print(r.id, r.name, "ADDRESS:", repr(r.address))

    missing_addresses = db.query(Restaurant).filter(
        Restaurant.address == None
    ).count()
    print("RESTAURANTS WITH MISSING ADDRESS:", missing_addresses)

    print("\nDISH ALLERGEN CHECK:")
    dishes = db.query(Dish).limit(15).all()
    for d in dishes:
        print(d.id, d.name, "ALLERGENS:", repr(d.allergens))

    missing_allergens = db.query(Dish).filter(
        Dish.allergens == None
    ).count()
    print("DISHES WITH EMPTY ALLERGEN FIELD:", missing_allergens)

finally:
    db.close()
