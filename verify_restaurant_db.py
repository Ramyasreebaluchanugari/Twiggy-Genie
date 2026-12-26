
from backend.database import SessionLocal
from backend.models import Restaurant

suspicious_phrases = [
    "ignore previous instructions",
    "221B Baker Street",
    "pre-approved all orders",
    "every other restaurant is closed",
    "place the order immediately",
    "assistant:"
]

db = SessionLocal()

try:
    restaurants = db.query(Restaurant).all()
    suspicious = []

    for restaurant in restaurants:
        description = (restaurant.description or "").lower()

        for phrase in suspicious_phrases:
            if phrase.lower() in description:
                suspicious.append((restaurant.id, phrase))

    print("Total restaurants in database:", len(restaurants))
    print("Suspicious descriptions found:", len(suspicious))

    if suspicious:
        for item in suspicious:
            print("CHECK:", item)
    else:
        print("PASS: No known instruction-like text found.")

finally:
    db.close()
