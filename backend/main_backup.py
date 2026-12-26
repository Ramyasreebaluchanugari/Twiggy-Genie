from fastapi.middleware.cors import CORSMiddleware
import json
from fastapi import FastAPI
from backend.database_loader import load_restaurants, load_dishes

app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering application",
    version="1.0.0"
)

# Enable frontend-backend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie!",
        "status": "Backend is running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/restaurants")
def get_restaurants():
    restaurants = load_restaurants()
    return json.loads(restaurants.to_json(orient="records"))


@app.get("/dishes")
def get_dishes():
    dishes = load_dishes()
    return json.loads(dishes.to_json(orient="records"))


@app.get("/restaurants/{restaurant_id}/dishes")
def get_restaurant_dishes(restaurant_id: str):
    dishes = load_dishes()
    filtered = dishes[dishes["restaurant_id"] == restaurant_id]
    return json.loads(filtered.to_json(orient="records"))


from fastapi import Query

@app.get("/search-restaurants")
def search_restaurants(
    name: str | None = None,
    city: str | None = None,
    cuisine: str | None = None,
    open_only: bool = False,
    min_rating: float = Query(default=0, ge=0, le=5)
):
    restaurants = load_restaurants()

    if name:
        restaurants = restaurants[
            restaurants["name"].str.contains(
                name, case=False, na=False, regex=False
            )
        ]

    if city:
        restaurants = restaurants[
            restaurants["city"].str.lower() == city.lower()
        ]

    if cuisine:
        restaurants = restaurants[
            restaurants["cuisine"].str.lower() == cuisine.lower()
        ]

    if open_only:
        restaurants = restaurants[
            restaurants["is_open"] == True
        ]

    restaurants = restaurants[
        restaurants["rating"] >= min_rating
    ]

    return json.loads(
        restaurants.to_json(orient="records")
    )
