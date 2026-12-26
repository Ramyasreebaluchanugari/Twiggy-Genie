
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    ForeignKey,
    DateTime,
    UniqueConstraint
)
from sqlalchemy.sql import func

from backend.database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(String, primary_key=True)
    name = Column(String)
    city = Column(String)
    cuisine = Column(String)
    rating = Column(Float)
    address = Column(String)

    description = Column(String)
    lat = Column(Float)
    lng = Column(Float)
    open_hours = Column(String)
    price_band = Column(Integer)

    is_open = Column(Boolean, default=True)


class Dish(Base):
    __tablename__ = "dishes"

    id = Column(String, primary_key=True)
    restaurant_id = Column(String, ForeignKey("restaurants.id"))
    name = Column(String)
    price = Column(Float)
    veg_type = Column(String)
    jain_friendly = Column(Boolean)
    spice_level = Column(Integer)
    allergens = Column(String)

    prep_minutes = Column(Integer)
    rating = Column(Float)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    city = Column(String)
    address = Column(String)
    diet = Column(String)
    allergens = Column(String)
    budget = Column(Float)
    auth_token = Column(String, unique=True)


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    dish_id = Column(String, ForeignKey("dishes.id"))
    quantity = Column(Integer, default=1)

    __table_args__ = (
        UniqueConstraint("user_id", "dish_id"),
    )


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    total_amount = Column(Float)
    delivery_address = Column(String)
    status = Column(String, default="placed")
    created_at = Column(DateTime, server_default=func.now())


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    dish_id = Column(String)
    dish_name = Column(String)
    price = Column(Float)
    quantity = Column(Integer)
