from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from datetime import datetime
from database.mongodb import users_collection

router = APIRouter(prefix="/auth", tags=["Authentication"])


# ---------- Request Schemas ----------

class SignupRequest(BaseModel):
    name: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ---------- Signup ----------

@router.post("/signup")
def signup(data: SignupRequest):
    # Check if user already exists
    if users_collection.find_one({"email": data.email}):
        raise HTTPException(status_code=400, detail="User already exists")

    user_doc = {
        "name": data.name,
        "email": data.email,
        "password": data.password,  # ⚠️ Plain text for DEMO only
        "created_at": datetime.utcnow()
    }

    result = users_collection.insert_one(user_doc)

    return {
        "message": "Signup successful",
        "user_id": str(result.inserted_id),
        "name": data.name,
        "email": data.email
    }


# ---------- Login ----------

@router.post("/login")
def login(data: LoginRequest):
    user = users_collection.find_one({"email": data.email})

    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if user["password"] != data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return {
        "user_id": str(user["_id"]),
        "name": user["name"],
        "email": user["email"]
    }
