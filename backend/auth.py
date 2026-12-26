
import secrets

from pydantic import BaseModel, Field, field_validator, EmailStr
from pwdlib import PasswordHash

from backend.database import SessionLocal, Base, engine
from backend.models import User

# Create database tables
Base.metadata.create_all(bind=engine)

# Password hashing
password_hash = PasswordHash.recommended()


# =====================================
# SIGNUP INPUT VALIDATION
# =====================================

class SignupRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)
    city: str = Field(min_length=2, max_length=100)
    address: str | None = None
    diet: str = "veg"
    allergens: list[str] = Field(default_factory=list)
    budget: int = Field(default=500, ge=1)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        return value.lower().strip()

    @field_validator("diet")
    @classmethod
    def validate_diet(cls, value):
        allowed = ["veg", "jain", "eggetarian", "nonveg"]

        value = value.strip().lower()

        if value not in allowed:
            raise ValueError("Invalid diet preference")

        return value

    @field_validator("allergens")
    @classmethod
    def normalize_allergens(cls, value):
        return sorted({
            item.strip().lower().replace(" ", "_")
            for item in value
            if item and item.strip()
        })


# =====================================
# LOGIN INPUT VALIDATION
# =====================================

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        return value.lower().strip()


# =====================================
# SIGNUP FUNCTION
# =====================================

def signup_user(data: SignupRequest):
    db = SessionLocal()

    try:
        existing_user = db.query(User).filter(
            User.email == data.email
        ).first()

        if existing_user:
            return {"error": "Email already registered"}

        user = User(
            name=data.name,
            email=data.email,
            password_hash=password_hash.hash(data.password),
            city=data.city,
            address=data.address,
            diet=data.diet,
            allergens=",".join(data.allergens),
            budget=data.budget,
            auth_token=secrets.token_urlsafe(32)
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        return {
            "message": "Signup successful",
            "token": user.auth_token,
            "user_id": user.id,
            "name": user.name
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# =====================================
# LOGIN FUNCTION
# =====================================

def login_user(data: LoginRequest):
    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.email == data.email
        ).first()

        if not user or not password_hash.verify(
            data.password,
            user.password_hash
        ):
            return {"error": "Invalid email or password"}

        # Generate a fresh authentication token
        user.auth_token = secrets.token_urlsafe(32)

        db.commit()

        return {
            "message": "Login successful",
            "token": user.auth_token,
            "user_id": user.id,
            "name": user.name
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
