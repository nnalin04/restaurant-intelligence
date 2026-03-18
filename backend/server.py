from fastapi import FastAPI, APIRouter, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pathlib import Path
import os
import logging
from datetime import datetime, timedelta
from typing import List, Optional
import re
import uuid

# Import local modules
from models import (
    UserCreate, UserLogin, User, Token, UserRole,
    ExpenseCreate, ExpenseUpdate, Expense, ExpenseStatus, InputType,
    IncomeCreate, IncomeUpdate, Income,
    InventoryItemCreate, InventoryItemUpdate, InventoryItem,
    AIReceiptProcessRequest, AIReceiptProcessResponse,
    DashboardSummary, CashflowData,
    CategoryCreate, Category
)
from auth import (
    get_password_hash, verify_password, create_access_token,
    get_current_user, require_role
)
from ai_provider import get_ai_provider
from rag_system import get_rag_system

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create FastAPI app
app = FastAPI(title="AI Restaurant Intelligence API")
api_router = APIRouter(prefix="/api")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize AI Provider (can be changed via env variable)
AI_PROVIDER_TYPE = os.getenv("AI_PROVIDER_TYPE", "openai")

def get_available_providers() -> List[str]:
    providers = []
    if os.getenv("OPENAI_API_KEY") or os.getenv("EMERGENT_LLM_KEY"):
        providers.append("openai")
    if os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"):
        providers.append("gemini")
    providers.append("mock")
    return providers

def normalize_provider(provider_name: Optional[str]) -> Optional[str]:
    if not provider_name:
        return None
    name = provider_name.strip().lower()
    if name in ("gemini", "google"):
        return "gemini"
    if name == "openai":
        return "openai"
    if name == "mock":
        return "mock"
    return name

def get_provider_instance(provider_override: Optional[str] = None):
    provider_name = normalize_provider(provider_override) or AI_PROVIDER_TYPE
    available = get_available_providers()
    if provider_name not in available:
        raise HTTPException(
            status_code=400,
            detail=f"AI provider '{provider_name}' is not available. Available: {', '.join(available)}"
        )
    return get_ai_provider(provider_name)


# Helper function to map MongoDB _id to id for Pydantic
def map_mongo_to_model(doc: dict, model_class):
    """Convert MongoDB document to Pydantic model"""
    if not doc:
        return None
    doc_copy = {k: v for k, v in doc.items() if k != "_id"}
    doc_copy["id"] = doc["_id"]
    return model_class(**doc_copy)


def _coerce_float(value: Optional[object]) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.strip()
        if not cleaned:
            return None
        cleaned = cleaned.replace(",", "")
        cleaned = re.sub(r"[^0-9.\-]", "", cleaned)
        if not cleaned or cleaned in ("-", "."):
            return None
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None


def _normalize_line_items(items: Optional[list]) -> Optional[list]:
    if not items:
        return None
    normalized: List[dict] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        normalized_item = {
            "item": item.get("item") or item.get("name"),
            "quantity": _coerce_float(item.get("quantity")),
            "unit": item.get("unit"),
            "unit_price": _coerce_float(item.get("unit_price") or item.get("price")),
            "total_price": _coerce_float(item.get("total_price") or item.get("total")),
        }
        if any(value is not None and value != "" for value in normalized_item.values()):
            normalized.append(normalized_item)
    return normalized or None


def _sum_line_items(line_items: Optional[list]) -> Optional[float]:
    if not line_items:
        return None
    total = 0.0
    has_value = False
    for item in line_items:
        if not isinstance(item, dict):
            continue
        total_price = _coerce_float(item.get("total_price"))
        if total_price is not None:
            total += total_price
            has_value = True
            continue
        unit_price = _coerce_float(item.get("unit_price"))
        quantity = _coerce_float(item.get("quantity"))
        if unit_price is not None and quantity is not None:
            total += unit_price * quantity
            has_value = True
    return total if has_value else None


# ===========================
# AUTH ENDPOINTS
# ===========================

@api_router.post("/auth/register", response_model=Token)
async def register(user_data: UserCreate):
    """Register a new user. First user of a business becomes owner."""
    
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create or get business
    business_id = None
    business_name = None
    if user_data.role == UserRole.OWNER:
        # Create new business
        if not user_data.business_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Business name required for owner registration"
            )
        business_doc = {
            "_id": str(uuid.uuid4()),
            "name": user_data.business_name,
            "created_at": datetime.utcnow()
        }
        await db.businesses.insert_one(business_doc)
        business_id = business_doc["_id"]
        business_name = business_doc["name"]
        
        # Create default categories
        default_categories = ["Food", "Utilities", "Supplies", "Transport", "Staff", "Inventory", "Other"]
        for cat_name in default_categories:
            await db.categories.insert_one({
                "_id": str(uuid.uuid4()),
                "business_id": business_id,
                "name": cat_name,
                "type": "expense",
                "created_at": datetime.utcnow()
            })
    else:
        # For manager/staff, they need an invite or business_id (simplified for MVP - auto-assign)
        # In production, you'd implement invite system
        first_business = await db.businesses.find_one()
        if not first_business:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No business found. Please register as owner first."
            )
        business_id = first_business["_id"]
        business_name = first_business.get("name")
    
    # Create user
    user_doc = {
        "_id": str(uuid.uuid4()),
        "email": user_data.email,
        "password_hash": get_password_hash(user_data.password),
        "name": user_data.name,
        "role": user_data.role,
        "business_id": business_id,
        "business_name": business_name,
        "created_at": datetime.utcnow()
    }
    
    await db.users.insert_one(user_doc)
    
    # Create access token
    access_token = create_access_token(
        data={
            "sub": user_doc["_id"],
            "email": user_doc["email"],
            "role": user_doc["role"],
            "business_id": business_id
        }
    )
    
    user_obj = map_mongo_to_model(user_doc, User)
    
    return Token(access_token=access_token, token_type="bearer", user=user_obj)


@api_router.post("/auth/login", response_model=Token)
async def login(credentials: UserLogin):
    """Login user and return JWT token"""
    
    # Find user
    user_doc = await db.users.find_one({"email": credentials.email})
    if not user_doc or not verify_password(credentials.password, user_doc["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Create access token
    access_token = create_access_token(
        data={
            "sub": user_doc["_id"],
            "email": user_doc["email"],
            "role": user_doc["role"],
            "business_id": user_doc["business_id"]
        }
    )
    
    user_obj = map_mongo_to_model(user_doc, User)
    
    return Token(access_token=access_token, token_type="bearer", user=user_obj)


@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current user info"""
    
    user_doc = await db.users.find_one({"_id": current_user["sub"]})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    return map_mongo_to_model(user_doc, User)


# ===========================
# EXPENSE ENDPOINTS
# ===========================

@api_router.post("/expenses", response_model=Expense)
async def create_expense(
    expense_data: ExpenseCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new expense (all roles can create)"""
    
    # Get user details
    user_doc = await db.users.find_one({"_id": current_user["sub"]})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Create expense document
    expense_doc = {
        "_id": str(uuid.uuid4()),
        "business_id": current_user["business_id"],
        "user_id": current_user["sub"],
        "user_name": user_doc["name"],
        "amount": expense_data.amount,
        "category": expense_data.category,
        "vendor": expense_data.vendor,
        "date": expense_data.date,
        "description": expense_data.description,
        "image_base64": expense_data.image_base64,
        "raw_input_type": expense_data.raw_input_type,
        "ai_confidence": expense_data.ai_confidence,
        "line_items": expense_data.line_items,
        "status": ExpenseStatus.PENDING if current_user["role"] != UserRole.OWNER else ExpenseStatus.APPROVED,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    await db.expenses.insert_one(expense_doc)
    
    # Log audit
    await db.audit_logs.insert_one({
        "_id": str(uuid.uuid4()),
        "business_id": current_user["business_id"],
        "user_id": current_user["sub"],
        "action": "create_expense",
        "entity_type": "expense",
        "entity_id": expense_doc["_id"],
        "changes": expense_data.dict(),
        "timestamp": datetime.utcnow()
    })
    
    return map_mongo_to_model(expense_doc, Expense)


@api_router.get("/expenses", response_model=List[Expense])
async def get_expenses(
    status: Optional[ExpenseStatus] = None,
    category: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Get expenses with optional filters"""
    
    # Build query
    query = {"business_id": current_user["business_id"]}
    
    # Role-based filtering
    if current_user["role"] == UserRole.STAFF:
        query["user_id"] = current_user["sub"]  # Staff can only see their own
    
    if status:
        query["status"] = status
    if category:
        query["category"] = category
    if start_date:
        query["date"] = {"$gte": start_date}
    if end_date:
        query.setdefault("date", {})["$lte"] = end_date
    
    # Fetch expenses
    cursor = db.expenses.find(query).sort("created_at", -1).limit(limit)
    expenses = await cursor.to_list(length=limit)
    
    return [map_mongo_to_model(exp, Expense) for exp in expenses]


@api_router.get("/expenses/{expense_id}", response_model=Expense)
async def get_expense(
    expense_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get a single expense by ID"""
    
    expense_doc = await db.expenses.find_one({
        "_id": expense_id,
        "business_id": current_user["business_id"]
    })
    
    if not expense_doc:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    # Check permissions
    if current_user["role"] == UserRole.STAFF and expense_doc["user_id"] != current_user["sub"]:
        raise HTTPException(status_code=403, detail="Not authorized to view this expense")
    
    return map_mongo_to_model(expense_doc, Expense)


@api_router.put("/expenses/{expense_id}", response_model=Expense)
async def update_expense(
    expense_id: str,
    expense_update: ExpenseUpdate,
    current_user: dict = Depends(require_role([UserRole.OWNER, UserRole.MANAGER]))
):
    """Update an expense (Owner and Manager only)"""
    
    expense_doc = await db.expenses.find_one({
        "_id": expense_id,
        "business_id": current_user["business_id"]
    })
    
    if not expense_doc:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    # Prepare update data
    update_data = {k: v for k, v in expense_update.dict(exclude_unset=True).items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()
    
    # Update in database
    await db.expenses.update_one(
        {"_id": expense_id},
        {"$set": update_data}
    )
    
    # Get updated document
    updated_doc = await db.expenses.find_one({"_id": expense_id})
    
    # Log audit
    await db.audit_logs.insert_one({
        "_id": str(uuid.uuid4()),
        "business_id": current_user["business_id"],
        "user_id": current_user["sub"],
        "action": "update_expense",
        "entity_type": "expense",
        "entity_id": expense_id,
        "changes": update_data,
        "timestamp": datetime.utcnow()
    })
    
    return map_mongo_to_model(updated_doc, Expense)


@api_router.delete("/expenses/{expense_id}")
async def delete_expense(
    expense_id: str,
    current_user: dict = Depends(require_role([UserRole.OWNER]))
):
    """Delete an expense (Owner only)"""
    
    result = await db.expenses.delete_one({
        "_id": expense_id,
        "business_id": current_user["business_id"]
    })
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    # Log audit
    await db.audit_logs.insert_one({
        "_id": str(uuid.uuid4()),
        "business_id": current_user["business_id"],
        "user_id": current_user["sub"],
        "action": "delete_expense",
        "entity_type": "expense",
        "entity_id": expense_id,
        "changes": {},
        "timestamp": datetime.utcnow()
    })
    
    return {"message": "Expense deleted successfully"}


# ===========================
# INCOME ENDPOINTS
# ===========================

@api_router.post("/income", response_model=Income)
async def create_income(
    income_data: IncomeCreate,
    current_user: dict = Depends(require_role([UserRole.OWNER, UserRole.MANAGER]))
):
    """Create a new income record (Owner and Manager only)"""

    user_doc = await db.users.find_one({"_id": current_user["sub"]})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")

    income_doc = {
        "_id": str(uuid.uuid4()),
        "business_id": current_user["business_id"],
        "user_id": current_user["sub"],
        "user_name": user_doc["name"],
        "amount": income_data.amount,
        "source": income_data.source,
        "payment_mode": income_data.payment_mode,
        "date": income_data.date,
        "description": income_data.description,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }

    await db.incomes.insert_one(income_doc)

    await db.audit_logs.insert_one({
        "_id": str(uuid.uuid4()),
        "business_id": current_user["business_id"],
        "user_id": current_user["sub"],
        "action": "create_income",
        "entity_type": "income",
        "entity_id": income_doc["_id"],
        "changes": income_data.dict(),
        "timestamp": datetime.utcnow()
    })

    return map_mongo_to_model(income_doc, Income)


@api_router.get("/income", response_model=List[Income])
async def get_income(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 100,
    current_user: dict = Depends(require_role([UserRole.OWNER, UserRole.MANAGER]))
):
    """Get income records with optional filters"""

    query = {"business_id": current_user["business_id"]}

    if start_date:
        query["date"] = {"$gte": start_date}
    if end_date:
        query.setdefault("date", {})["$lte"] = end_date

    cursor = db.incomes.find(query).sort("created_at", -1).limit(limit)
    incomes = await cursor.to_list(length=limit)

    return [map_mongo_to_model(inc, Income) for inc in incomes]


@api_router.put("/income/{income_id}", response_model=Income)
async def update_income(
    income_id: str,
    income_update: IncomeUpdate,
    current_user: dict = Depends(require_role([UserRole.OWNER, UserRole.MANAGER]))
):
    """Update an income record (Owner and Manager only)"""

    income_doc = await db.incomes.find_one({
        "_id": income_id,
        "business_id": current_user["business_id"]
    })

    if not income_doc:
        raise HTTPException(status_code=404, detail="Income record not found")

    update_data = {k: v for k, v in income_update.dict(exclude_unset=True).items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()

    await db.incomes.update_one(
        {"_id": income_id},
        {"$set": update_data}
    )

    updated_doc = await db.incomes.find_one({"_id": income_id})

    await db.audit_logs.insert_one({
        "_id": str(uuid.uuid4()),
        "business_id": current_user["business_id"],
        "user_id": current_user["sub"],
        "action": "update_income",
        "entity_type": "income",
        "entity_id": income_id,
        "changes": update_data,
        "timestamp": datetime.utcnow()
    })

    return map_mongo_to_model(updated_doc, Income)


@api_router.delete("/income/{income_id}")
async def delete_income(
    income_id: str,
    current_user: dict = Depends(require_role([UserRole.OWNER]))
):
    """Delete an income record (Owner only)"""

    result = await db.incomes.delete_one({
        "_id": income_id,
        "business_id": current_user["business_id"]
    })

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Income record not found")

    await db.audit_logs.insert_one({
        "_id": str(uuid.uuid4()),
        "business_id": current_user["business_id"],
        "user_id": current_user["sub"],
        "action": "delete_income",
        "entity_type": "income",
        "entity_id": income_id,
        "changes": {},
        "timestamp": datetime.utcnow()
    })

    return {"message": "Income record deleted successfully"}


# ===========================
# INVENTORY ENDPOINTS
# ===========================

@api_router.post("/inventory", response_model=InventoryItem)
async def create_inventory_item(
    item_data: InventoryItemCreate,
    current_user: dict = Depends(require_role([UserRole.OWNER, UserRole.MANAGER]))
):
    """Create a new inventory item (Owner and Manager only)"""

    item_doc = {
        "_id": str(uuid.uuid4()),
        "business_id": current_user["business_id"],
        "item_name": item_data.item_name,
        "unit": item_data.unit,
        "quantity": item_data.quantity,
        "min_threshold": item_data.min_threshold,
        "vendor": item_data.vendor,
        "notes": item_data.notes,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }

    await db.inventory_items.insert_one(item_doc)

    await db.audit_logs.insert_one({
        "_id": str(uuid.uuid4()),
        "business_id": current_user["business_id"],
        "user_id": current_user["sub"],
        "action": "create_inventory_item",
        "entity_type": "inventory_item",
        "entity_id": item_doc["_id"],
        "changes": item_data.dict(),
        "timestamp": datetime.utcnow()
    })

    return map_mongo_to_model(item_doc, InventoryItem)


@api_router.get("/inventory", response_model=List[InventoryItem])
async def get_inventory(
    limit: int = 200,
    current_user: dict = Depends(require_role([UserRole.OWNER, UserRole.MANAGER]))
):
    """Get inventory items for the business"""

    cursor = db.inventory_items.find({
        "business_id": current_user["business_id"]
    }).sort("updated_at", -1).limit(limit)
    items = await cursor.to_list(length=limit)

    return [map_mongo_to_model(item, InventoryItem) for item in items]


@api_router.put("/inventory/{item_id}", response_model=InventoryItem)
async def update_inventory_item(
    item_id: str,
    item_update: InventoryItemUpdate,
    current_user: dict = Depends(require_role([UserRole.OWNER, UserRole.MANAGER]))
):
    """Update an inventory item (Owner and Manager only)"""

    item_doc = await db.inventory_items.find_one({
        "_id": item_id,
        "business_id": current_user["business_id"]
    })

    if not item_doc:
        raise HTTPException(status_code=404, detail="Inventory item not found")

    update_data = {k: v for k, v in item_update.dict(exclude_unset=True).items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()

    await db.inventory_items.update_one(
        {"_id": item_id},
        {"$set": update_data}
    )

    updated_doc = await db.inventory_items.find_one({"_id": item_id})

    await db.audit_logs.insert_one({
        "_id": str(uuid.uuid4()),
        "business_id": current_user["business_id"],
        "user_id": current_user["sub"],
        "action": "update_inventory_item",
        "entity_type": "inventory_item",
        "entity_id": item_id,
        "changes": update_data,
        "timestamp": datetime.utcnow()
    })

    return map_mongo_to_model(updated_doc, InventoryItem)


@api_router.delete("/inventory/{item_id}")
async def delete_inventory_item(
    item_id: str,
    current_user: dict = Depends(require_role([UserRole.OWNER]))
):
    """Delete an inventory item (Owner only)"""

    result = await db.inventory_items.delete_one({
        "_id": item_id,
        "business_id": current_user["business_id"]
    })

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Inventory item not found")

    await db.audit_logs.insert_one({
        "_id": str(uuid.uuid4()),
        "business_id": current_user["business_id"],
        "user_id": current_user["sub"],
        "action": "delete_inventory_item",
        "entity_type": "inventory_item",
        "entity_id": item_id,
        "changes": {},
        "timestamp": datetime.utcnow()
    })

    return {"message": "Inventory item deleted successfully"}


# ===========================
# AI PROCESSING ENDPOINTS
# ===========================

@api_router.post("/ai/process-receipt", response_model=AIReceiptProcessResponse)
async def process_receipt(
    request: AIReceiptProcessRequest,
    current_user: dict = Depends(get_current_user)
):
    """Process a receipt image using AI to extract structured data"""
    
    try:
        # Get AI provider (allow per-request override)
        ai_provider = get_provider_instance(request.provider)
        
        # Process receipt
        result = await ai_provider.process_receipt(request.image_base64)

        line_items = _normalize_line_items(result.get("line_items"))
        subtotal = _coerce_float(result.get("subtotal"))
        tax = _coerce_float(result.get("tax"))
        total = _coerce_float(result.get("total"))
        amount = _coerce_float(result.get("amount"))

        if total is None and subtotal is not None and tax is not None:
            total = subtotal + tax

        if total is None:
            total = _sum_line_items(line_items)

        if amount is None:
            amount = total or subtotal

        result.update({
            "amount": amount,
            "line_items": line_items,
            "subtotal": subtotal,
            "tax": tax,
            "total": total,
            "currency": result.get("currency"),
        })

        if request.auto_create:
            if not amount or not result.get("date"):
                result["created"] = False
                return AIReceiptProcessResponse(**result)

            user_doc = await db.users.find_one({"_id": current_user["sub"]})
            if not user_doc:
                raise HTTPException(status_code=404, detail="User not found")

            expense_doc = {
                "_id": str(uuid.uuid4()),
                "business_id": current_user["business_id"],
                "user_id": current_user["sub"],
                "user_name": user_doc["name"],
                "amount": amount,
                "category": result.get("category") or "Other",
                "vendor": result.get("vendor"),
                "date": result.get("date"),
                "description": result.get("description"),
                "image_base64": request.image_base64,
                "raw_input_type": InputType.IMAGE,
                "ai_confidence": result.get("confidence"),
                "line_items": line_items,
                "status": ExpenseStatus.PENDING if current_user["role"] != UserRole.OWNER else ExpenseStatus.APPROVED,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }

            await db.expenses.insert_one(expense_doc)

            await db.audit_logs.insert_one({
                "_id": str(uuid.uuid4()),
                "business_id": current_user["business_id"],
                "user_id": current_user["sub"],
                "action": "create_expense",
                "entity_type": "expense",
                "entity_id": expense_doc["_id"],
                "changes": {
                    "amount": amount,
                    "category": expense_doc["category"],
                    "vendor": expense_doc["vendor"],
                    "date": expense_doc["date"],
                    "description": expense_doc["description"],
                    "ai_confidence": expense_doc["ai_confidence"],
                    "line_items": expense_doc["line_items"],
                    "source": "ai_process_receipt"
                },
                "timestamp": datetime.utcnow()
            })

            result["created"] = True
            result["created_expense_id"] = expense_doc["_id"]
        else:
            result["created"] = None

        return AIReceiptProcessResponse(**result)
        
    except Exception as e:
        logger.error(f"Error processing receipt: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process receipt: {str(e)}"
        )


@api_router.post("/ai/categorize")
async def categorize_expense(
    description: str,
    vendor: Optional[str] = None,
    provider: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Categorize an expense using AI"""
    
    try:
        ai_provider = get_provider_instance(provider)
        result = await ai_provider.categorize_expense(description, vendor)
        return result
        
    except Exception as e:
        logger.error(f"Error categorizing expense: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to categorize: {str(e)}"
        )


@api_router.post("/ai/chat")
async def ai_chat(
    request: dict,
    current_user: dict = Depends(get_current_user)
):
    """RAG-powered AI chat for intelligent insights"""
    
    try:
        message = request.get("message", "")
        context = request.get("context", {})
        provider_override = request.get("provider")
        business_id = current_user["business_id"]
        
        # Get RAG system
        rag = get_rag_system()
        
        # Retrieve relevant historical context
        historical_context = rag.retrieve_relevant_context(business_id, message, limit=3)
        
        # Build enhanced context
        context_text = f"""
You are an AI Restaurant Intelligence Assistant analyzing data for this restaurant.

Current Data:
- Total Expenses: ₹{context.get('total_expenses', 0):.2f}
- Expense Count: {context.get('expense_count', 0)}
- Pending Count: {context.get('pending_count', 0)}
- Categories: {', '.join([c['name'] for c in context.get('categories', [])])}

Recent Expenses:
{chr(10).join([f"- {e.get('category', 'N/A')}: ₹{e.get('amount', 0):.2f} ({e.get('vendor', 'N/A')})" for e in context.get('recent_expenses', [])[:5]])}

Historical Insights:
{chr(10).join([f"- [{doc['source']}] {doc['content'][:200]}..." for doc in historical_context])}

User Question: {message}

Provide a concise, actionable response with specific recommendations based on the data.
"""
        
        # Use AI provider to get response
        ai_provider = get_provider_instance(provider_override)
        response_text = await ai_provider.generate_text(
            prompt=context_text,
            system_message="You are an expert restaurant management consultant. Provide specific, data-driven insights and recommendations. Be concise but thorough."
        )

        # Store this interaction in RAG
        rag.store_recommendation(business_id, response_text, {
            "query": message,
            "expense_count": context.get('expense_count', 0)
        })
        
        return {"response": response_text}
        
    except Exception as e:
        logger.error(f"Error in AI chat: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Chat failed: {str(e)}"
        )


@api_router.post("/ai/analyze-patterns")
async def analyze_patterns(
    current_user: dict = Depends(get_current_user)
):
    """Analyze expense patterns and store insights"""
    
    try:
        business_id = current_user["business_id"]
        
        # Get all expenses
        expenses = await db.expenses.find({
            "business_id": business_id
        }).to_list(1000)
        
        # Get RAG system
        rag = get_rag_system()
        
        # Analyze and store patterns
        rag.analyze_and_store_patterns(business_id, expenses)
        
        return {"message": "Pattern analysis complete", "expenses_analyzed": len(expenses)}
        
    except Exception as e:
        logger.error(f"Error analyzing patterns: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Pattern analysis failed: {str(e)}"
        )


@api_router.get("/ai/providers")
async def list_ai_providers(current_user: dict = Depends(get_current_user)):
    """List available AI providers for this environment"""
    return {
        "default": AI_PROVIDER_TYPE,
        "providers": get_available_providers()
    }


# ===========================
# DASHBOARD ENDPOINTS
# ===========================

@api_router.get("/dashboard/summary", response_model=DashboardSummary)
async def get_dashboard_summary(
    current_user: dict = Depends(require_role([UserRole.OWNER, UserRole.MANAGER]))
):
    """Get dashboard summary with key metrics"""
    
    business_id = current_user["business_id"]
    
    # Get all expenses for the business
    expenses = await db.expenses.find({"business_id": business_id}).to_list(1000)
    
    # Calculate metrics
    total_expenses = sum(exp["amount"] for exp in expenses if exp["status"] == ExpenseStatus.APPROVED)
    expense_count = len([exp for exp in expenses if exp["status"] == ExpenseStatus.APPROVED])
    pending_count = len([exp for exp in expenses if exp["status"] == ExpenseStatus.PENDING])
    
    # Categories breakdown
    categories_breakdown = {}
    for exp in expenses:
        if exp["status"] == ExpenseStatus.APPROVED:
            cat = exp["category"]
            categories_breakdown[cat] = categories_breakdown.get(cat, 0) + exp["amount"]
    
    categories_list = [{"name": k, "value": v} for k, v in categories_breakdown.items()]
    
    # Recent expenses (last 10)
    recent_expenses = sorted(
        [map_mongo_to_model(exp, Expense) for exp in expenses if exp["status"] == ExpenseStatus.APPROVED],
        key=lambda x: x.created_at,
        reverse=True
    )[:10]
    
    return DashboardSummary(
        total_expenses=total_expenses,
        expense_count=expense_count,
        pending_count=pending_count,
        categories_breakdown=categories_list,
        recent_expenses=recent_expenses
    )


@api_router.get("/dashboard/cashflow", response_model=List[CashflowData])
async def get_cashflow(
    days: int = 30,
    current_user: dict = Depends(require_role([UserRole.OWNER, UserRole.MANAGER]))
):
    """Get cashflow data for the last N days"""
    
    business_id = current_user["business_id"]
    
    # Calculate date range
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    start_date_str = start_date.strftime("%Y-%m-%d")
    end_date_str = end_date.strftime("%Y-%m-%d")
    
    # Get expenses in date range
    expenses = await db.expenses.find({
        "business_id": business_id,
        "status": ExpenseStatus.APPROVED,
        "date": {"$gte": start_date_str, "$lte": end_date_str}
    }).to_list(10000)

    # Get income in date range
    incomes = await db.incomes.find({
        "business_id": business_id,
        "date": {"$gte": start_date_str, "$lte": end_date_str}
    }).to_list(10000)
    
    # Group by date
    daily_data = {}
    for exp in expenses:
        date_str = exp["date"]
        if date_str not in daily_data:
            daily_data[date_str] = {"inflow": 0, "outflow": 0}
        daily_data[date_str]["outflow"] += exp["amount"]

    for inc in incomes:
        date_str = inc["date"]
        if date_str not in daily_data:
            daily_data[date_str] = {"inflow": 0, "outflow": 0}
        daily_data[date_str]["inflow"] += inc["amount"]
    
    # Convert to list
    cashflow_list = [
        CashflowData(
            date=date,
            inflow=data["inflow"],
            outflow=data["outflow"],
            net=data["inflow"] - data["outflow"]
        )
        for date, data in sorted(daily_data.items())
    ]
    
    return cashflow_list


# ===========================
# CATEGORY ENDPOINTS
# ===========================

@api_router.get("/categories", response_model=List[Category])
async def get_categories(
    current_user: dict = Depends(get_current_user)
):
    """Get all categories for the business"""
    
    categories = await db.categories.find({
        "business_id": current_user["business_id"]
    }).to_list(100)
    
    # Map _id to id for Pydantic models
    return [map_mongo_to_model(cat, Category) for cat in categories]


@api_router.post("/categories", response_model=Category)
async def create_category(
    category_data: CategoryCreate,
    current_user: dict = Depends(require_role([UserRole.OWNER]))
):
    """Create a new category (Owner only)"""
    
    # Check if category already exists
    existing = await db.categories.find_one({
        "business_id": current_user["business_id"],
        "name": category_data.name
    })
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Category already exists"
        )
    
    # Create category
    category_doc = {
        "_id": str(uuid.uuid4()),
        "business_id": current_user["business_id"],
        "name": category_data.name,
        "type": category_data.type,
        "created_at": datetime.utcnow()
    }
    
    await db.categories.insert_one(category_doc)
    
    return map_mongo_to_model(category_doc, Category)


# ===========================
# ROOT ENDPOINT
# ===========================

@api_router.get("/")
async def root():
    return {
        "message": "AI Restaurant Intelligence API",
        "version": "1.0.0",
        "ai_provider": AI_PROVIDER_TYPE
    }


# Include router in app
app.include_router(api_router)


# Shutdown event
@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
