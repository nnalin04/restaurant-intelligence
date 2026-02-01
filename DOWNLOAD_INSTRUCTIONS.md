# 📥 How to Download and Setup This Project Locally

## Quick Guide to Get Your Code

Since you're running this in the Emergent platform, here are the best ways to get the complete codebase to your local machine:

---

## Method 1: Download via Emergent Platform (Recommended)

### Step 1: Export from Emergent
1. Look for **"Download"** or **"Export Project"** button in the Emergent UI
2. Click it to download the entire project as a ZIP file
3. Save it to your local machine

### Step 2: Extract and Setup
```bash
# Extract the ZIP file
unzip ai-restaurant-platform.zip
cd ai-restaurant-platform

# Your project structure should look like:
# ├── backend/
# ├── frontend/
# ├── web-dashboard/
# └── README.md
```

---

## Method 2: Manual File Copy (If Export Not Available)

If there's no direct download option, you can copy the files manually:

### Step 1: Create Local Project Structure
```bash
# Create the main directory
mkdir ai-restaurant-platform
cd ai-restaurant-platform

# Create subdirectories
mkdir -p backend frontend web-dashboard
```

### Step 2: Copy Files from Each Directory

**Backend Files to Copy:**
```bash
cd backend
# Copy these files:
- server.py
- models.py
- auth.py
- ai_provider.py
- rag_system.py
- requirements.txt
- .env (and edit with your keys)
```

**Frontend (Mobile App) Files:**
```bash
cd frontend
# Copy the entire directory structure:
- app/
- contexts/
- package.json
- app.json
- tsconfig.json
- .env
```

**Web Dashboard Files:**
```bash
cd web-dashboard
# Copy the entire directory structure:
- src/
- public/ (if exists)
- package.json
- vite.config.js
- tailwind.config.js
- index.html
```

---

## Method 3: Create Downloadable Archive

If you want to prepare a download link, you can create an archive:

```bash
# In the Emergent environment, run:
cd /app
tar -czf restaurant-intelligence.tar.gz \
  backend/ \
  frontend/ \
  web-dashboard/ \
  README.md \
  RAG_SYSTEM_DOCUMENTATION.md

# This creates a compressed file you can download
```

---

## After Downloading - Local Setup

### Prerequisites Installation

#### Install Python 3.11+
```bash
# macOS (using Homebrew)
brew install python@3.11

# Ubuntu/Debian
sudo apt update
sudo apt install python3.11 python3.11-venv

# Windows
# Download from python.org
```

#### Install Node.js 18+
```bash
# macOS (using Homebrew)
brew install node

# Ubuntu/Debian
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Windows
# Download from nodejs.org
```

#### Install MongoDB
```bash
# macOS
brew tap mongodb/brew
brew install mongodb-community

# Ubuntu
wget -qO - https://www.mongodb.org/static/pgp/server-6.0.asc | sudo apt-key add -
sudo apt-get install -y mongodb-org

# Windows
# Download from mongodb.com
```

#### Install Yarn
```bash
npm install -g yarn
```

---

### Setup Backend

```bash
cd ai-restaurant-platform/backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Edit .env file
nano .env  # or use any text editor
# Add your EMERGENT_LLM_KEY and other configs

# Start MongoDB
# macOS/Linux:
sudo systemctl start mongod
# OR
brew services start mongodb-community

# Run backend server
uvicorn server:app --host 0.0.0.0 --port 8001 --reload

# Backend should now be running at:
# http://localhost:8001
```

---

### Setup Mobile App

```bash
cd ai-restaurant-platform/frontend

# Install dependencies
yarn install

# Edit .env file
nano .env  # or use any text editor
# Update EXPO_PUBLIC_BACKEND_URL=http://localhost:8001

# Install Expo CLI globally (if not already)
npm install -g expo-cli

# Start Expo development server
npx expo start

# Options:
# - Press 'a' to open Android emulator
# - Press 'i' to open iOS simulator
# - Scan QR code with Expo Go app on your phone
```

#### Install Expo Go App (For Testing on Real Device)
- **iOS**: Download "Expo Go" from App Store
- **Android**: Download "Expo Go" from Play Store
- Scan the QR code shown in terminal

---

### Setup Web Dashboard

```bash
cd ai-restaurant-platform/web-dashboard

# Install dependencies
yarn install

# Edit .env file
nano .env  # or use any text editor
# Update VITE_API_URL=http://localhost:8001

# Start development server
yarn dev

# Web dashboard should open at:
# http://localhost:3001
```

---

## Common Issues & Solutions

### Issue 1: MongoDB Connection Failed
```bash
# Check if MongoDB is running
mongod --version

# Start MongoDB service
sudo systemctl start mongod  # Linux
brew services start mongodb-community  # macOS

# Check connection
mongo --eval "db.version()"
```

### Issue 2: Port Already in Use
```bash
# If port 8001 is busy
# Kill the process using the port
sudo lsof -i :8001
sudo kill -9 <PID>

# Or change port in backend
uvicorn server:app --host 0.0.0.0 --port 8002 --reload
```

### Issue 3: Python Module Not Found
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall requirements
pip install -r requirements.txt
```

### Issue 4: Expo Not Starting
```bash
# Clear Expo cache
npx expo start --clear

# Reset Metro bundler
rm -rf node_modules
yarn install
npx expo start
```

### Issue 5: Web Dashboard Build Errors
```bash
# Clear node_modules and reinstall
rm -rf node_modules yarn.lock
yarn install

# Clear Vite cache
rm -rf node_modules/.vite
yarn dev
```

---

## Verifying Everything Works

### Test Backend API
```bash
# Check health
curl http://localhost:8001/api/

# Should return:
# {"message":"AI Restaurant Intelligence API","version":"1.0.0"}
```

### Test Mobile App
1. Open Expo app on phone
2. Scan QR code from terminal
3. App should load and show login screen

### Test Web Dashboard
1. Open browser to http://localhost:3001
2. Should see login page
3. Register a new account

---

## Getting Your API Key

### Emergent Universal LLM Key
The project uses `EMERGENT_LLM_KEY` for AI features. This key should already be in your `.env` file:

```env
EMERGENT_LLM_KEY=sk-emergent-025F293E4Da53B4B88
```

If you need a new key or want to use your own OpenAI key:
1. Go to https://emergent.sh/profile
2. Navigate to Universal Key section
3. Copy your key
4. Update in `backend/.env`

---

## Quick Start Commands

Once everything is set up:

```bash
# Terminal 1 - Backend
cd backend
source venv/bin/activate
uvicorn server:app --reload

# Terminal 2 - Mobile App
cd frontend
npx expo start

# Terminal 3 - Web Dashboard
cd web-dashboard
yarn dev
```

---

## Project URLs

After starting all services:

- **Backend API**: http://localhost:8001
- **API Docs**: http://localhost:8001/docs (FastAPI auto-docs)
- **Mobile App**: Expo Go app (scan QR code)
- **Web Dashboard**: http://localhost:3001

---

## Need Help?

### Documentation
- **README.md**: Main project documentation
- **RAG_SYSTEM_DOCUMENTATION.md**: Detailed RAG system docs

### Common Commands Cheat Sheet
```bash
# Backend
cd backend && source venv/bin/activate && uvicorn server:app --reload

# Mobile
cd frontend && npx expo start --clear

# Web
cd web-dashboard && yarn dev

# Install new Python package
pip install package-name && pip freeze > requirements.txt

# Install new Node package (frontend)
cd frontend && yarn add package-name

# Install new Node package (web)
cd web-dashboard && yarn add package-name
```

---

## Success Checklist ✅

- [ ] Downloaded and extracted project
- [ ] Python 3.11+ installed
- [ ] Node.js 18+ installed
- [ ] MongoDB installed and running
- [ ] Backend dependencies installed
- [ ] Backend server running on port 8001
- [ ] Frontend dependencies installed
- [ ] Expo app running
- [ ] Web dashboard dependencies installed
- [ ] Web dashboard running on port 3001
- [ ] Can access login page on mobile/web
- [ ] Can register new user
- [ ] Can create expense
- [ ] AI chat responds to questions

---

**You're all set! Your AI Restaurant Intelligence Platform is now running locally! 🎉**
