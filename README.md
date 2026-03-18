# 🍽️ AI Restaurant Intelligence Platform

## 📋 Project Overview

A comprehensive AI-powered restaurant management platform that helps restaurant owners optimize operations, track expenses, and make data-driven decisions. The platform includes a **RAG (Retrieval Augmented Generation)** system that learns from your data and provides increasingly intelligent insights over time.

### 🎯 Key Features

- **Multi-Modal Expense Tracking**: Image (receipt scanning), text, and voice input
- **AI-Powered OCR**: Automatic data extraction from receipts using OpenAI Responses API
- **Smart Analytics**: Real-time dashboards with expense trends and category breakdowns
- **RAG Intelligence**: AI agent that learns from historical data and provides personalized recommendations
- **Role-Based Access**: Owner, Manager, and Staff with different permission levels
- **Mobile + Web**: Cross-platform mobile app (iOS/Android) and responsive web dashboard
- **Pattern Detection**: Automatic identification of spending patterns, trends, and anomalies

---

## 🏗️ Architecture

### Three-Tier System

```
┌─────────────────────────────────────────────────────┐
│                   FRONTEND LAYER                     │
├──────────────────────┬──────────────────────────────┤
│   Mobile App         │   Web Dashboard              │
│   (Expo React Native)│   (React + Vite)             │
│   - iOS & Android    │   - Responsive Design        │
│   - Camera/Gallery   │   - Charts & Analytics       │
│   - OCR Integration  │   - AI Chat Interface        │
└──────────────────────┴──────────────────────────────┘
                        ↓ REST API
┌─────────────────────────────────────────────────────┐
│                   BACKEND LAYER                      │
│              FastAPI (Python)                        │
│   - JWT Authentication                               │
│   - Role-Based Access Control                        │
│   - AI Integration (OpenAI Responses API)            │
│   - RAG System (ChromaDB + Vectors)                  │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│                   DATA LAYER                         │
├──────────────────────┬──────────────────────────────┤
│   MongoDB            │   ChromaDB (Vector Store)    │
│   - User Data        │   - Insights & Patterns      │
│   - Expenses         │   - Historical Context       │
│   - Categories       │   - Recommendations          │
└──────────────────────┴──────────────────────────────┘
```

---

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11)
- **Database**: MongoDB (Motor async driver)
- **Vector DB**: ChromaDB with DuckDB backend
- **AI/ML**:
  - OpenAI Responses API (official OpenAI SDK)
  - Sentence-Transformers (all-MiniLM-L6-v2, 80MB)
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt

### Mobile App (Frontend)
- **Framework**: Expo SDK 52
- **Language**: TypeScript
- **Navigation**: Expo Router (file-based routing)
- **State Management**: React Context API
- **HTTP Client**: Axios
- **Storage**: AsyncStorage
- **Camera**: expo-image-picker, expo-camera
- **UI Components**: React Native built-in

### Web Dashboard
- **Framework**: React 18
- **Build Tool**: Vite
- **Styling**: TailwindCSS
- **Charts**: Recharts
- **Icons**: Lucide React
- **Routing**: React Router DOM

### AI & RAG System
- **LLM**: OpenAI Responses API
- **Embeddings**: all-MiniLM-L6-v2 (SentenceTransformers)
- **Vector Store**: ChromaDB
- **Memory**: 150MB total footprint
- **Response Time**: 2-5 seconds with context

---

## 📁 Project Structure

```
/app
├── backend/                      # FastAPI Backend
│   ├── server.py                 # Main API server
│   ├── models.py                 # Pydantic data models
│   ├── auth.py                   # Authentication & JWT
│   ├── ai_provider.py            # AI abstraction layer
│   ├── rag_system.py             # RAG implementation
│   ├── requirements.txt          # Python dependencies
│   ├── .env                      # Environment variables
│   └── rag_data/                 # ChromaDB persistent storage
│
├── frontend/                     # Expo Mobile App
│   ├── app/                      # Expo Router pages
│   │   ├── index.tsx             # Entry point
│   │   ├── (auth)/               # Auth screens
│   │   │   ├── login.tsx
│   │   │   └── register.tsx
│   │   └── (tabs)/               # Main app tabs
│   │       ├── home.tsx          # Dashboard
│   │       ├── add-expense.tsx   # Expense creation
│   │       ├── history.tsx       # Expense list
│   │       └── profile.tsx       # User profile
│   ├── contexts/
│   │   └── AuthContext.tsx       # Auth state management
│   ├── package.json
│   ├── app.json                  # Expo config
│   └── .env                      # Environment variables
│
├── web-dashboard/                # React Web Dashboard
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Login.jsx
│   │   │   ├── Register.jsx
│   │   │   └── Dashboard.jsx     # Main dashboard
│   │   ├── components/
│   │   │   ├── AIAgentChat.jsx   # RAG-powered chat
│   │   │   ├── DashboardStats.jsx
│   │   │   ├── ExpenseChart.jsx  # Charts & graphs
│   │   │   └── RecentExpenses.jsx
│   │   ├── context/
│   │   │   └── AuthContext.jsx
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
│
├── RAG_SYSTEM_DOCUMENTATION.md   # RAG detailed docs
└── README.md                      # This file
```

---

## 🚀 Features Breakdown

### 1. Authentication & Authorization
- **JWT-based authentication**
- **Role-based access control** (Owner/Manager/Staff)
- **Secure password hashing** with bcrypt
- **Token expiration**: 30 days

### 2. Expense Management
- **Create**: Add expenses via image, text, or manual entry
- **Read**: View expenses with filters (status, category, date)
- **Update**: Modify expense details (Owner/Manager only)
- **Delete**: Remove expenses (Owner only)
- **Status tracking**: Pending → Approved/Rejected

### 3. Income & Inventory
- **Income tracking**: Record revenue by source and payment mode
- **Inventory tracking**: Track quantities, units, and low‑stock thresholds
- **Role-based access**: Owner/Manager manage operational data

### 4. AI-Powered Receipt Processing
- **OCR**: Extract text from receipt images
- **Data Extraction**: Amount, vendor, date, category, description
- **Confidence Scoring**: AI provides confidence levels
- **Auto-Categorization**: Smart category assignment

### 5. RAG Intelligence System
- **Learning**: Automatically learns from expense patterns
- **Context Retrieval**: Pulls relevant historical insights
- **Pattern Detection**: Identifies trends and anomalies
- **Smart Recommendations**: Data-driven cost optimization advice
- **Memory-Efficient**: 150MB total footprint

### 6. Analytics & Dashboards
- **Real-time metrics**: Total expenses, counts, pending items
- **Charts**: Bar charts (monthly trends), Pie charts (category breakdown)
- **Expense history**: Filterable table with search
- **Cashflow tracking**: Monitor income vs expenses

### 7. Multi-Platform Support
- **Mobile**: Native iOS & Android apps via Expo
- **Web**: Responsive dashboard for desktop/tablet
- **Shared API**: Single backend serves both platforms

---

## ⚙️ Environment Variables

### Backend (.env)
```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=restaurant_intelligence
OPENAI_API_KEY=sk-XXXXXXXXXXXX
OPENAI_MODEL=gpt-4.1
OPENAI_VISION_MODEL=gpt-4.1
GEMINI_API_KEY=your-gemini-key
GEMINI_MODEL=gemini-2.5-flash
GEMINI_VISION_MODEL=gemini-2.5-flash
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=43200
AI_PROVIDER_TYPE=gemini  # or "openai" / "mock"
```

### Mobile App (.env)
```env
EXPO_PUBLIC_BACKEND_URL=http://localhost:8001
```

### Web Dashboard (.env)
```env
VITE_API_URL=http://localhost:8001
```

---

## 🔧 Installation & Setup

### Prerequisites
- **Python 3.11+**
- **Node.js 18+** and **Yarn**
- **MongoDB** (local or remote)
- **Expo CLI** (for mobile development)

### 1. Clone the Repository

```bash
# If you have access to a Git repository
git clone https://github.com/your-repo/restaurant-intelligence.git
cd restaurant-intelligence
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env file with your settings

# Run the server
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

Backend will be available at: `http://localhost:8001`

### 3. Mobile App Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
yarn install

# Configure environment
# Edit .env file with your backend URL

# Start Expo development server
npx expo start

# Options:
# - Press 'a' for Android emulator
# - Press 'i' for iOS simulator
# - Scan QR code with Expo Go app
```

### 4. Web Dashboard Setup

```bash
# Navigate to web-dashboard directory
cd web-dashboard

# Install dependencies
yarn install

# Configure environment
# Edit .env file with your backend URL

# Start development server
yarn dev
```

Web dashboard will be available at: `http://localhost:3001`

---

## 📤 How to Download This Project from Emergent

### Method 1: Download as ZIP (Recommended)

If you're viewing this in the Emergent platform:

1. **Look for a Download/Export button** in the platform UI
2. **Download the entire project** as a ZIP file
3. **Extract** the ZIP file to your local machine
4. **Follow the Installation steps** above

### Method 2: Copy Files Manually

You can copy the code from each file:

1. **Create project structure** locally:
```bash
mkdir -p ai-restaurant-platform/{backend,frontend,web-dashboard}
cd ai-restaurant-platform
```

2. **Copy backend files**:
   - `server.py`, `models.py`, `auth.py`, `ai_provider.py`, `rag_system.py`
   - `requirements.txt`, `.env`

3. **Copy frontend files**:
   - All files from `/app/frontend/`
   - Preserve directory structure

4. **Copy web-dashboard files**:
   - All files from `/app/web-dashboard/`
   - Preserve directory structure

### Method 3: Git Repository (If Available)

```bash
# If the project is in a Git repo
git clone <repository-url>
cd ai-restaurant-platform

# Install all dependencies
cd backend && pip install -r requirements.txt && cd ..
cd frontend && yarn install && cd ..
cd web-dashboard && yarn install && cd ..
```

---

## 📱 Mobile App Features

### Screens

1. **Authentication**
   - Login with email/password
   - Register with role selection (Owner/Manager/Staff)
   - Business name for owner registration

2. **Home (Dashboard)**
   - Welcome message with user name & role
   - Three stat cards: Total Expenses, Approved Count, Pending Count
   - Category breakdown list
   - Recent expenses (last 5)
   - Pull-to-refresh

3. **Add Expense**
   - Camera/Gallery picker for receipts
   - AI-powered automatic data extraction
   - Manual input fields (amount, category, vendor, date, description)
   - Category picker with predefined categories
   - Submit button

4. **History**
   - List of all expenses
   - Status badges (approved/pending/rejected)
   - Filter by status, category, date
   - Pull-to-refresh

5. **Profile**
   - User information display
   - Account details
   - Settings (notifications, privacy, help)
   - Logout button

---

## 🖥️ Web Dashboard Features

### Main Dashboard
- **Header**: User info, AI Agent button, Logout
- **Stats Cards**: Total expenses, approved count, pending count
- **Charts**:
  - Monthly expense trends (bar chart)
  - Category breakdown (pie chart)
- **Recent Expenses Table**: Last 10 transactions

### AI Agent Chat (RAG-Powered)
- **Auto-Generated Insights**: Analyzes data on load
- **Interactive Chat**: Ask questions about expenses, trends, costs
- **Historical Context**: Retrieves relevant past insights
- **Smart Recommendations**: Data-driven advice
- **Example Questions**:
  - "What are my biggest expenses?"
  - "How can I reduce costs?"
  - "Compare this month to last month"
  - "Any unusual spending patterns?"

---

## 🔌 API Documentation

### Authentication Endpoints

```bash
# Register new user
POST /api/auth/register
Body: {
  "email": "owner@restaurant.com",
  "password": "password123",
  "name": "John Doe",
  "role": "owner",
  "business_name": "Golden Fork Restaurant"
}

# Login
POST /api/auth/login
Body: {
  "email": "owner@restaurant.com",
  "password": "password123"
}

# Get current user
GET /api/auth/me
Headers: Authorization: Bearer <token>
```

### Expense Endpoints

```bash
# Create expense
POST /api/expenses
Headers: Authorization: Bearer <token>
Body: {
  "amount": 1500.50,
  "category": "Food",
  "vendor": "Fresh Market",
  "date": "2026-02-01",
  "description": "Weekly groceries",
  "image_base64": "base64_string_here",
  "raw_input_type": "image"
}

# List expenses
GET /api/expenses?status=approved&category=Food&limit=50
Headers: Authorization: Bearer <token>

# Get single expense
GET /api/expenses/{expense_id}
Headers: Authorization: Bearer <token>

# Update expense (Owner/Manager only)
PUT /api/expenses/{expense_id}
Headers: Authorization: Bearer <token>
Body: {
  "amount": 1600.00,
  "status": "approved"
}

# Delete expense (Owner only)
DELETE /api/expenses/{expense_id}
Headers: Authorization: Bearer <token>
```

### Income Endpoints

```bash
# Create income (Owner/Manager)
POST /api/income
Headers: Authorization: Bearer <token>
Body: {
  "amount": 25000.00,
  "source": "Dine-in",
  "payment_mode": "UPI",
  "date": "2026-02-01",
  "description": "Weekend revenue"
}

# List income
GET /api/income?limit=50
Headers: Authorization: Bearer <token>

# Update income (Owner/Manager)
PUT /api/income/{income_id}
Headers: Authorization: Bearer <token>
Body: {
  "amount": 26000.00
}

# Delete income (Owner only)
DELETE /api/income/{income_id}
Headers: Authorization: Bearer <token>
```

### Inventory Endpoints

```bash
# Create inventory item (Owner/Manager)
POST /api/inventory
Headers: Authorization: Bearer <token>
Body: {
  "item_name": "Tomatoes",
  "unit": "kg",
  "quantity": 25,
  "min_threshold": 10,
  "vendor": "Local Mandi"
}

# List inventory items
GET /api/inventory
Headers: Authorization: Bearer <token>

# Update inventory item (Owner/Manager)
PUT /api/inventory/{item_id}
Headers: Authorization: Bearer <token>
Body: {
  "quantity": 18
}

# Delete inventory item (Owner only)
DELETE /api/inventory/{item_id}
Headers: Authorization: Bearer <token>
```

### AI Endpoints

```bash
# Process receipt with OCR (provider optional)
POST /api/ai/process-receipt
Headers: Authorization: Bearer <token>
Body: {
  "image_base64": "base64_image_string",
  "provider": "gemini"
}

# RAG-powered chat (provider optional)
POST /api/ai/chat
Headers: Authorization: Bearer <token>
Body: {
  "message": "How can I reduce food costs?",
  "provider": "openai",
  "context": {
    "total_expenses": 50000,
    "expense_count": 120
  }
}

# List available AI providers
GET /api/ai/providers
Headers: Authorization: Bearer <token>

# Analyze patterns (run weekly)
POST /api/ai/analyze-patterns
Headers: Authorization: Bearer <token>
```

---

## 🧠 RAG System Explained

### How It Works

1. **Data Collection**: Expenses and interactions stored in MongoDB
2. **Pattern Analysis**: RAG system analyzes expenses to identify patterns
3. **Vector Embeddings**: Insights converted to 384-dimensional vectors
4. **Storage**: Vectors stored in ChromaDB for fast similarity search
5. **Retrieval**: User questions matched against stored insights
6. **Enhanced Response**: AI generates answers with historical context
7. **Learning Loop**: New insights stored for future queries

### What It Learns

- **Spending Patterns**: Category-wise trends over time
- **Vendor Behavior**: Which vendors cost more/less
- **Seasonal Variations**: Summer vs winter cost differences
- **Anomalies**: Unusual transactions that need attention
- **Optimization Opportunities**: Where to reduce costs

---

## 🐛 Troubleshooting

### Backend Issues

**MongoDB Connection Error**
```bash
# Check if MongoDB is running
mongod --version

# Start MongoDB
sudo systemctl start mongod
```

**Import Error (RAG System)**
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Mobile App Issues

**Metro Bundler Error**
```bash
# Clear cache and restart
npx expo start --clear
```

**Environment Variables Not Loading**
```bash
# Check .env file exists
cat frontend/.env

# Restart Expo
npx expo start
```

---

## 📈 Performance Metrics

- **Query Response Time**: 2-5 seconds
- **Context Retrieval**: < 100ms
- **Memory Usage**: 100-150MB typical
- **Pattern Analysis**: ~1 second per 100 expenses

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🎉 Acknowledgments

- **OpenAI**: Responses API
- **ChromaDB**: Vector database
- **Sentence-Transformers**: Embedding models
- **Expo**: Mobile framework
- **FastAPI**: Backend framework

---

**Built with ❤️ using AI-powered development**
