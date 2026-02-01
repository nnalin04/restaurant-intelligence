from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum

# Enums
class UserRole(str, Enum):
    OWNER = "owner"
    MANAGER = "manager"
    STAFF = "staff"

class ExpenseStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class InputType(str, Enum):
    IMAGE = "image"
    TEXT = "text"
    VOICE = "voice"

# User Models
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: UserRole = UserRole.MANAGER
    business_name: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(BaseModel):
    id: str
    email: str
    name: str
    role: UserRole
    business_id: str
    created_at: datetime

class Token(BaseModel):
    access_token: str
    token_type: str
    user: User

# Expense Models
class ExpenseCreate(BaseModel):
    amount: float
    category: str
    vendor: Optional[str] = None
    date: str
    description: Optional[str] = None
    image_base64: Optional[str] = None
    raw_input_type: InputType
    ai_confidence: Optional[float] = None

class ExpenseUpdate(BaseModel):
    amount: Optional[float] = None
    category: Optional[str] = None
    vendor: Optional[str] = None
    date: Optional[str] = None
    description: Optional[str] = None
    status: Optional[ExpenseStatus] = None

class Expense(BaseModel):
    id: str
    business_id: str
    user_id: str
    user_name: str
    amount: float
    category: str
    vendor: Optional[str] = None
    date: str
    description: Optional[str] = None
    image_base64: Optional[str] = None
    raw_input_type: InputType
    ai_confidence: Optional[float] = None
    status: ExpenseStatus
    created_at: datetime
    updated_at: datetime

# AI Processing Models
class AIReceiptProcessRequest(BaseModel):
    image_base64: str

class AIReceiptProcessResponse(BaseModel):
    amount: Optional[float] = None
    vendor: Optional[str] = None
    date: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    confidence: float
    raw_text: Optional[str] = None

# Dashboard Models
class DashboardSummary(BaseModel):
    total_expenses: float
    expense_count: int
    pending_count: int
    categories_breakdown: List[dict]
    recent_expenses: List[Expense]

class CashflowData(BaseModel):
    date: str
    inflow: float
    outflow: float
    net: float

# Category Models
class CategoryCreate(BaseModel):
    name: str
    type: str = "expense"

class Category(BaseModel):
    id: str
    business_id: str
    name: str
    type: str
    created_at: datetime
