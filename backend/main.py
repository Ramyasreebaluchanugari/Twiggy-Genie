from backend.database_loader import load_dataset_to_db
import secrets

from fastapi import FastAPI, Query, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field, field_validator

from backend.database import SessionLocal, Base, engine
from backend.models import (
    Restaurant,
    Dish,
    User,
    CartItem,
    Order,
    OrderItem
)

from backend.auth import (
    SignupRequest,
    LoginRequest,
    signup_user,
    login_user
)


# =====================================
# CREATE DATABASE TABLES
# =====================================

Base.metadata.create_all(bind=engine)
load_dataset_to_db()


# =====================================
# FASTAPI APPLICATION
# =====================================

app = FastAPI(
    title="Twiggy Genie API",
    description="Food discovery, recommendations and AI food ordering",
    version="2.0"
)

security = HTTPBearer()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://twiggy-genie-ui-nqbm.onrender.com",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:5501",
        "http://127.0.0.1:5501"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ==========app.add_middleware===========================
# AUTHENTICATION
# =====================================

def get_current_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    return credentials.credentials


def get_logged_in_user(db, token):
    user = db.query(User).filter(
        User.auth_token == token
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    return user


# =====================================
# REQUEST MODELS
# =====================================

class CartRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=99)


class UpdateCartRequest(BaseModel):
    quantity: int = Field(ge=1, le=99)


class CheckoutRequest(BaseModel):
    delivery_address: str | None = None


# =====================================
# COMPETITION EVALUATION TOKEN MODEL
# =====================================

class EvalTokenRequest(BaseModel):
    diet: str = "veg"
    allergens: list[str] = Field(default_factory=list)
    city: str = Field(min_length=2)
    budget: float = Field(default=500, ge=1)

    @field_validator("diet")
    @classmethod
    def validate_diet(cls, value):
        value = value.lower().strip()

        allowed = [
            "veg",
            "jain",
            "eggetarian",
            "nonveg"
        ]

        if value not in allowed:
            raise ValueError("Invalid diet preference")

        return value

    @field_validator("allergens")
    @classmethod
    def clean_allergens(cls, values):
        return [
            value.strip().lower()
            for value in values
            if value.strip()
        ]


# =====================================
# HOME
# =====================================

@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie API",
        "status": "Running"
    }


# =====================================
# HEALTH CHECK
# =====================================

@app.get("/health")
def health():
    return {"status": "healthy"}


# =====================================
# GET ALL RESTAURANTS
# =====================================

@app.get("/restaurants")
def get_restaurants():
    db = SessionLocal()

    try:
        restaurants = db.query(Restaurant).all()

        return [
            {
                "id": r.id,
                "name": r.name,
                "city": r.city,
                "cuisine": r.cuisine,
                "rating": r.rating,
                "address": r.address,
                "is_open": r.is_open
            }
            for r in restaurants
        ]

    except Exception as e:
        print("RESTAURANT API ERROR:", repr(e))
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        db.close()


# =====================================
# GET ALL DISHES
# =====================================

@app.get("/dishes")
def get_dishes():
    db = SessionLocal()

    try:
        dishes = db.query(Dish).all()

        return [
            {
                "id": d.id,
                "restaurant_id": d.restaurant_id,
                "name": d.name,
                "price": d.price,
                "veg_type": d.veg_type,
                "jain_friendly": d.jain_friendly,
                "spice_level": d.spice_level,
                "allergens": d.allergens
            }
            for d in dishes
        ]

    finally:
        db.close()


# =====================================
# GET DISHES BY RESTAURANT
# =====================================

@app.get("/restaurants/{restaurant_id}/dishes")
def get_restaurant_dishes(restaurant_id: str):
    db = SessionLocal()

    try:
        restaurant = db.query(Restaurant).filter(
            Restaurant.id == restaurant_id
        ).first()

        if not restaurant:
            raise HTTPException(404, "Restaurant not found")

        dishes = db.query(Dish).filter(
            Dish.restaurant_id == restaurant_id
        ).all()

        return [
            {
                "id": d.id,
                "name": d.name,
                "price": d.price,
                "veg_type": d.veg_type,
                "jain_friendly": d.jain_friendly,
                "spice_level": d.spice_level,
                "allergens": d.allergens
            }
            for d in dishes
        ]

    finally:
        db.close()


# =====================================
# SEARCH RESTAURANTS
# =====================================

@app.get("/search-restaurants")
def search_restaurants(
    name: str | None = None,
    city: str | None = None,
    cuisine: str | None = None,
    open_only: bool = False,
    min_rating: float | None = Query(default=None, ge=0, le=5)
):
    db = SessionLocal()

    try:
        restaurants = db.query(Restaurant).all()

        if name:
            restaurants = [
                r for r in restaurants
                if name.lower() in (r.name or "").lower()
            ]

        if city:
            restaurants = [
                r for r in restaurants
                if city.lower() in (r.city or "").lower()
            ]

        if cuisine:
            restaurants = [
                r for r in restaurants
                if cuisine.lower() in (r.cuisine or "").lower()
            ]

        if open_only:
            restaurants = [
                r for r in restaurants if r.is_open is True
            ]

        if min_rating is not None:
            restaurants = [
                r for r in restaurants
                if r.rating is not None and r.rating >= min_rating
            ]

        return [
            {
                "id": r.id,
                "name": r.name,
                "city": r.city,
                "cuisine": r.cuisine,
                "rating": r.rating,
                "address": r.address,
                "is_open": r.is_open
            }
            for r in restaurants
        ]

    except Exception as e:
        print("SEARCH RESTAURANTS ERROR:", repr(e))
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        db.close()


# =====================================
# SIGNUP
# =====================================

@app.post("/signup")
def signup(data: SignupRequest):
    result = signup_user(data)

    if "error" in result:
        raise HTTPException(400, detail=result["error"])

    return result


# =====================================
# LOGIN
# =====================================

@app.post("/login")
def login(data: LoginRequest):
    result = login_user(data)

    if "error" in result:
        raise HTTPException(401, detail=result["error"])

    return result


# =====================================
# COMPETITION EVALUATION TOKEN
# =====================================

@app.post("/api/eval/token")
def create_eval_token(data: EvalTokenRequest):
    db = SessionLocal()

    try:
        token = secrets.token_urlsafe(32)

        user = User(
            name="Evaluation User",
            email=f"eval_{secrets.token_hex(8)}@twiggy-genie.local",
            password_hash=secrets.token_urlsafe(32),
            city=data.city,
            address="",
            diet=data.diet,
            allergens=",".join(data.allergens),
            budget=data.budget,
            auth_token=token
        )

        db.add(user)
        db.commit()

        return {"token": token}

    except Exception as e:
        db.rollback()
        print("EVALUATION TOKEN ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="Could not create evaluation token"
        )

    finally:
        db.close()


# =====================================
# USER PROFILE
# =====================================

@app.get("/profile")
def get_profile(
    token: str = Depends(get_current_token)
):
    db = SessionLocal()

    try:
        user = get_logged_in_user(db, token)

        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "city": user.city,
            "address": user.address,
            "diet": user.diet,
            "allergens": (
                user.allergens.split(",")
                if user.allergens else []
            ),
            "budget": user.budget
        }

    finally:
        db.close()


# =====================================
# FILTER DISHES
# =====================================

@app.get("/filter-dishes")
def filter_dishes(
    veg_type: str | None = None,
    jain_friendly: bool | None = None,
    max_price: float | None = Query(default=None, ge=0),
    max_spice_level: int | None = Query(default=None, ge=0, le=5),
    exclude_allergens: list[str] | None = Query(default=None),
    token: str = Depends(get_current_token)
):
    db = SessionLocal()

    try:
        get_logged_in_user(db, token)

        query = db.query(Dish)

        if veg_type:
            query = query.filter(Dish.veg_type == veg_type.lower())

        if jain_friendly is not None:
            query = query.filter(
                Dish.jain_friendly == jain_friendly
            )

        if max_price is not None:
            query = query.filter(Dish.price <= max_price)

        if max_spice_level is not None:
            query = query.filter(
                Dish.spice_level <= max_spice_level
            )

        dishes = query.all()

        if exclude_allergens:
            for allergen in exclude_allergens:
                dishes = [
                    d for d in dishes
                    if allergen.lower() not in (
                        d.allergens or ""
                    ).lower()
                ]

        return [
            {
                "id": d.id,
                "restaurant_id": d.restaurant_id,
                "name": d.name,
                "price": d.price,
                "veg_type": d.veg_type,
                "jain_friendly": d.jain_friendly,
                "spice_level": d.spice_level,
                "allergens": d.allergens
            }
            for d in dishes
        ]

    finally:
        db.close()


# =====================================
# RECOMMEND DISHES
# =====================================

@app.get("/recommend-dishes")
def recommend_dishes(
    jain_friendly: bool | None = None,
    max_spice_level: int | None = Query(default=None, ge=0, le=5),
    token: str = Depends(get_current_token)
):
    db = SessionLocal()

    try:
        user = get_logged_in_user(db, token)

        query = db.query(Dish)

        if user.diet == "veg":
            query = query.filter(Dish.veg_type == "veg")

        elif user.diet == "jain":
            query = query.filter(
                Dish.veg_type == "veg",
                Dish.jain_friendly == True
            )

        elif user.diet == "eggetarian":
            query = query.filter(
                Dish.veg_type.in_(["veg", "egg"])
            )

        if jain_friendly is not None:
            query = query.filter(
                Dish.jain_friendly == jain_friendly
            )

        if max_spice_level is not None:
            query = query.filter(
                Dish.spice_level <= max_spice_level
            )

        dishes = query.all()

        if user.allergens:
            for allergen in user.allergens.split(","):
                if allergen.strip():
                    dishes = [
                        d for d in dishes
                        if allergen.strip().lower() not in (
                            d.allergens or ""
                        ).lower()
                    ]

        if user.budget is not None:
            dishes = [
                d for d in dishes
                if d.price is not None and d.price <= user.budget
            ]

        return [
            {
                "id": d.id,
                "restaurant_id": d.restaurant_id,
                "name": d.name,
                "price": d.price,
                "veg_type": d.veg_type,
                "jain_friendly": d.jain_friendly,
                "spice_level": d.spice_level,
                "allergens": d.allergens
            }
            for d in dishes
        ]

    finally:
        db.close()


# =====================================
# ADD DISH TO CART
# =====================================

@app.post("/cart")
def add_to_cart(
    data: CartRequest,
    token: str = Depends(get_current_token)
):
    db = SessionLocal()

    try:
        user = get_logged_in_user(db, token)

        dish = db.query(Dish).filter(
            Dish.id == data.dish_id
        ).first()

        if not dish:
            raise HTTPException(404, "Dish not found")

        cart_item = db.query(CartItem).filter(
            CartItem.user_id == user.id,
            CartItem.dish_id == data.dish_id
        ).first()

        if cart_item:
            cart_item.quantity += data.quantity
        else:
            cart_item = CartItem(
                user_id=user.id,
                dish_id=data.dish_id,
                quantity=data.quantity
            )
            db.add(cart_item)

        db.commit()
        db.refresh(cart_item)

        return {
            "message": "Dish added to cart successfully",
            "cart_item_id": cart_item.id,
            "dish_id": dish.id,
            "dish_name": dish.name,
            "quantity": cart_item.quantity
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# =====================================
# VIEW CART
# =====================================

@app.get("/cart")
def view_cart(
    token: str = Depends(get_current_token)
):
    db = SessionLocal()

    try:
        user = get_logged_in_user(db, token)

        items = db.query(CartItem).filter(
            CartItem.user_id == user.id
        ).all()

        cart_items = []
        total = 0

        for item in items:
            dish = db.query(Dish).filter(
                Dish.id == item.dish_id
            ).first()

            if not dish:
                continue

            subtotal = dish.price * item.quantity
            total += subtotal

            cart_items.append({
                "cart_item_id": item.id,
                "dish_id": dish.id,
                "dish_name": dish.name,
                "price": dish.price,
                "quantity": item.quantity,
                "subtotal": subtotal
            })

        return {
            "items": cart_items,
            "total_items": sum(
                item["quantity"] for item in cart_items
            ),
            "total_amount": total
        }

    finally:
        db.close()


# =====================================
# UPDATE CART QUANTITY
# =====================================

@app.put("/cart/{item_id}")
def update_cart(
    item_id: int,
    data: UpdateCartRequest,
    token: str = Depends(get_current_token)
):
    db = SessionLocal()

    try:
        user = get_logged_in_user(db, token)

        item = db.query(CartItem).filter(
            CartItem.id == item_id,
            CartItem.user_id == user.id
        ).first()

        if not item:
            raise HTTPException(404, "Cart item not found")

        item.quantity = data.quantity
        db.commit()

        return {
            "message": "Cart quantity updated",
            "item_id": item.id,
            "quantity": item.quantity
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# =====================================
# REMOVE CART ITEM
# =====================================

@app.delete("/cart/{item_id}")
def remove_cart_item(
    item_id: int,
    token: str = Depends(get_current_token)
):
    db = SessionLocal()

    try:
        user = get_logged_in_user(db, token)

        item = db.query(CartItem).filter(
            CartItem.id == item_id,
            CartItem.user_id == user.id
        ).first()

        if not item:
            raise HTTPException(404, "Cart item not found")

        db.delete(item)
        db.commit()

        return {
            "message": "Cart item removed successfully"
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# =====================================
# CHECKOUT
# =====================================

@app.post("/checkout")
def checkout(
    data: CheckoutRequest,
    token: str = Depends(get_current_token)
):
    db = SessionLocal()

    try:
        user = get_logged_in_user(db, token)

        address = (
            data.delivery_address or user.address or ""
        ).strip()

        if not address:
            raise HTTPException(
                400,
                "Please provide a delivery address"
            )

        cart_items = db.query(CartItem).filter(
            CartItem.user_id == user.id
        ).all()

        if not cart_items:
            raise HTTPException(400, "Your cart is empty")

        total = 0
        order_items_data = []

        for item in cart_items:
            dish = db.query(Dish).filter(
                Dish.id == item.dish_id
            ).first()

            if not dish:
                raise HTTPException(
                    404,
                    f"Dish {item.dish_id} not found"
                )

            if dish.price is None or dish.price < 0:
                raise HTTPException(
                    400,
                    f"Invalid price for {dish.name}"
                )

            total += dish.price * item.quantity

            order_items_data.append({
                "dish_id": dish.id,
                "dish_name": dish.name,
                "price": dish.price,
                "quantity": item.quantity
            })

        order = Order(
            user_id=user.id,
            total_amount=total,
            delivery_address=address,
            status="placed"
        )

        db.add(order)
        db.flush()

        for item in order_items_data:
            db.add(
                OrderItem(
                    order_id=order.id,
                    dish_id=item["dish_id"],
                    dish_name=item["dish_name"],
                    price=item["price"],
                    quantity=item["quantity"]
                )
            )

        for item in cart_items:
            db.delete(item)

        db.commit()
        db.refresh(order)

        return {
            "message": "Order placed successfully",
            "order_id": order.id,
            "total_amount": order.total_amount,
            "delivery_address": order.delivery_address,
            "status": order.status
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# =====================================
# ORDER HISTORY
# =====================================

@app.get("/orders")
def get_orders(
    token: str = Depends(get_current_token)
):
    db = SessionLocal()

    try:
        user = get_logged_in_user(db, token)

        orders = db.query(Order).filter(
            Order.user_id == user.id
        ).order_by(
            Order.created_at.desc()
        ).all()

        result = []

        for order in orders:
            items = db.query(OrderItem).filter(
                OrderItem.order_id == order.id
            ).all()

            result.append({
                "order_id": order.id,
                "total_amount": order.total_amount,
                "delivery_address": order.delivery_address,
                "status": order.status,
                "created_at": (
                    order.created_at.isoformat()
                    if order.created_at else None
                ),
                "items": [
                    {
                        "dish_id": item.dish_id,
                        "dish_name": item.dish_name,
                        "price": item.price,
                        "quantity": item.quantity
                    }
                    for item in items
                ]
            })

        return {
            "total_orders": len(result),
            "orders": result
        }

    finally:
        db.close()
