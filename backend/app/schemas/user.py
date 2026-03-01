from pydantic import BaseModel, EmailStr, Field


# =========================
# Signup Schema
# =========================
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8)
    is_driver: bool = False


# =========================
# Login Schema (NEW)
# =========================
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# =========================
# Response Schema
# =========================
class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    is_driver: bool
    is_active: bool

    model_config = {
        "from_attributes": True
    }