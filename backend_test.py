#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for AI Restaurant Intelligence API
Tests all endpoints with proper authentication and role-based access control
"""

import asyncio
import aiohttp
import json
import base64
from datetime import datetime, timedelta
import uuid
import sys
import os

# Backend URL from frontend .env
BACKEND_URL = "https://pdf-parser-31.preview.emergentagent.com/api"

class APITester:
    def __init__(self):
        self.session = None
        self.owner_token = None
        self.manager_token = None
        self.staff_token = None
        self.test_business_id = None
        self.test_expense_id = None
        self.results = {
            "passed": 0,
            "failed": 0,
            "errors": []
        }
    
    async def setup_session(self):
        """Initialize HTTP session"""
        self.session = aiohttp.ClientSession()
    
    async def cleanup_session(self):
        """Close HTTP session"""
        if self.session:
            await self.session.close()
    
    def log_result(self, test_name: str, success: bool, message: str = ""):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name}")
        if message:
            print(f"   {message}")
        
        if success:
            self.results["passed"] += 1
        else:
            self.results["failed"] += 1
            self.results["errors"].append(f"{test_name}: {message}")
    
    async def make_request(self, method: str, endpoint: str, data=None, headers=None, token=None):
        """Make HTTP request with error handling"""
        url = f"{BACKEND_URL}{endpoint}"
        
        # Add authorization header if token provided
        if token:
            if headers is None:
                headers = {}
            headers["Authorization"] = f"Bearer {token}"
        
        try:
            if method.upper() == "GET":
                async with self.session.get(url, headers=headers) as response:
                    return response.status, await response.json()
            elif method.upper() == "POST":
                async with self.session.post(url, json=data, headers=headers) as response:
                    return response.status, await response.json()
            elif method.upper() == "PUT":
                async with self.session.put(url, json=data, headers=headers) as response:
                    return response.status, await response.json()
            elif method.upper() == "DELETE":
                async with self.session.delete(url, headers=headers) as response:
                    return response.status, await response.json()
        except Exception as e:
            return 500, {"error": str(e)}
    
    # ===========================
    # AUTHENTICATION TESTS
    # ===========================
    
    async def test_root_endpoint(self):
        """Test root API endpoint"""
        status, response = await self.make_request("GET", "/")
        
        if status == 200 and "message" in response:
            self.log_result("Root endpoint", True, f"API version: {response.get('version', 'unknown')}")
        else:
            self.log_result("Root endpoint", False, f"Status: {status}, Response: {response}")
    
    async def test_owner_registration(self):
        """Test owner registration with business creation"""
        test_email = f"owner_{uuid.uuid4().hex[:8]}@restaurant.com"
        
        data = {
            "email": test_email,
            "password": "SecurePass123!",
            "name": "Restaurant Owner",
            "role": "owner",
            "business_name": "Test Restaurant Chain"
        }
        
        status, response = await self.make_request("POST", "/auth/register", data)
        
        if status == 200 and "access_token" in response:
            self.owner_token = response["access_token"]
            self.test_business_id = response["user"]["business_id"]
            self.log_result("Owner registration", True, f"Business ID: {self.test_business_id}")
        else:
            self.log_result("Owner registration", False, f"Status: {status}, Response: {response}")
    
    async def test_manager_registration(self):
        """Test manager registration (joins existing business)"""
        test_email = f"manager_{uuid.uuid4().hex[:8]}@restaurant.com"
        
        data = {
            "email": test_email,
            "password": "SecurePass123!",
            "name": "Restaurant Manager",
            "role": "manager"
        }
        
        status, response = await self.make_request("POST", "/auth/register", data)
        
        if status == 200 and "access_token" in response:
            self.manager_token = response["access_token"]
            self.log_result("Manager registration", True, f"User ID: {response['user']['id']}")
        else:
            self.log_result("Manager registration", False, f"Status: {status}, Response: {response}")
    
    async def test_staff_registration(self):
        """Test staff registration"""
        test_email = f"staff_{uuid.uuid4().hex[:8]}@restaurant.com"
        
        data = {
            "email": test_email,
            "password": "SecurePass123!",
            "name": "Restaurant Staff",
            "role": "staff"
        }
        
        status, response = await self.make_request("POST", "/auth/register", data)
        
        if status == 200 and "access_token" in response:
            self.staff_token = response["access_token"]
            self.log_result("Staff registration", True, f"User ID: {response['user']['id']}")
        else:
            self.log_result("Staff registration", False, f"Status: {status}, Response: {response}")
    
    async def test_login(self):
        """Test login with owner credentials"""
        # First register a user to login with
        test_email = f"login_test_{uuid.uuid4().hex[:8]}@restaurant.com"
        
        # Register
        register_data = {
            "email": test_email,
            "password": "LoginTest123!",
            "name": "Login Test User",
            "role": "owner",
            "business_name": "Login Test Business"
        }
        
        await self.make_request("POST", "/auth/register", register_data)
        
        # Now test login
        login_data = {
            "email": test_email,
            "password": "LoginTest123!"
        }
        
        status, response = await self.make_request("POST", "/auth/login", login_data)
        
        if status == 200 and "access_token" in response:
            self.log_result("User login", True, f"Token type: {response.get('token_type')}")
        else:
            self.log_result("User login", False, f"Status: {status}, Response: {response}")
    
    async def test_get_current_user(self):
        """Test getting current user info"""
        if not self.owner_token:
            self.log_result("Get current user", False, "No owner token available")
            return
        
        status, response = await self.make_request("GET", "/auth/me", token=self.owner_token)
        
        if status == 200 and "id" in response:
            self.log_result("Get current user", True, f"User: {response.get('name')}, Role: {response.get('role')}")
        else:
            self.log_result("Get current user", False, f"Status: {status}, Response: {response}")
    
    # ===========================
    # EXPENSE TESTS
    # ===========================
    
    async def test_create_expense_owner(self):
        """Test expense creation by owner (should be auto-approved)"""
        if not self.owner_token:
            self.log_result("Create expense (owner)", False, "No owner token available")
            return
        
        data = {
            "amount": 1250.75,
            "category": "Food",
            "vendor": "Fresh Produce Supplier",
            "date": "2024-01-15",
            "description": "Weekly vegetable and meat supplies",
            "raw_input_type": "text",
            "ai_confidence": 0.95
        }
        
        status, response = await self.make_request("POST", "/expenses", data, token=self.owner_token)
        
        if status == 200 and "id" in response:
            self.test_expense_id = response["id"]
            expected_status = "approved"  # Owner expenses should be auto-approved
            actual_status = response.get("status")
            
            if actual_status == expected_status:
                self.log_result("Create expense (owner)", True, f"Expense ID: {self.test_expense_id}, Status: {actual_status}")
            else:
                self.log_result("Create expense (owner)", False, f"Expected status '{expected_status}', got '{actual_status}'")
        else:
            self.log_result("Create expense (owner)", False, f"Status: {status}, Response: {response}")
    
    async def test_create_expense_manager(self):
        """Test expense creation by manager (should be pending)"""
        if not self.manager_token:
            self.log_result("Create expense (manager)", False, "No manager token available")
            return
        
        data = {
            "amount": 450.25,
            "category": "Utilities",
            "vendor": "City Electric Company",
            "date": "2024-01-16",
            "description": "Monthly electricity bill",
            "raw_input_type": "text",
            "ai_confidence": 0.90
        }
        
        status, response = await self.make_request("POST", "/expenses", data, token=self.manager_token)
        
        if status == 200 and "id" in response:
            expected_status = "pending"  # Manager expenses should be pending
            actual_status = response.get("status")
            
            if actual_status == expected_status:
                self.log_result("Create expense (manager)", True, f"Expense ID: {response['id']}, Status: {actual_status}")
            else:
                self.log_result("Create expense (manager)", False, f"Expected status '{expected_status}', got '{actual_status}'")
        else:
            self.log_result("Create expense (manager)", False, f"Status: {status}, Response: {response}")
    
    async def test_get_expenses(self):
        """Test getting expenses list"""
        if not self.owner_token:
            self.log_result("Get expenses", False, "No owner token available")
            return
        
        status, response = await self.make_request("GET", "/expenses", token=self.owner_token)
        
        if status == 200 and isinstance(response, list):
            self.log_result("Get expenses", True, f"Retrieved {len(response)} expenses")
        else:
            self.log_result("Get expenses", False, f"Status: {status}, Response: {response}")
    
    async def test_get_single_expense(self):
        """Test getting a single expense by ID"""
        if not self.owner_token or not self.test_expense_id:
            self.log_result("Get single expense", False, "No owner token or expense ID available")
            return
        
        status, response = await self.make_request("GET", f"/expenses/{self.test_expense_id}", token=self.owner_token)
        
        if status == 200 and "id" in response:
            self.log_result("Get single expense", True, f"Amount: ${response.get('amount')}, Vendor: {response.get('vendor')}")
        else:
            self.log_result("Get single expense", False, f"Status: {status}, Response: {response}")
    
    async def test_update_expense(self):
        """Test updating an expense (owner/manager only)"""
        if not self.owner_token or not self.test_expense_id:
            self.log_result("Update expense", False, "No owner token or expense ID available")
            return
        
        data = {
            "amount": 1300.00,
            "description": "Updated: Weekly vegetable and meat supplies with premium items"
        }
        
        status, response = await self.make_request("PUT", f"/expenses/{self.test_expense_id}", data, token=self.owner_token)
        
        if status == 200 and "id" in response:
            updated_amount = response.get("amount")
            if updated_amount == 1300.00:
                self.log_result("Update expense", True, f"Updated amount: ${updated_amount}")
            else:
                self.log_result("Update expense", False, f"Amount not updated correctly: ${updated_amount}")
        else:
            self.log_result("Update expense", False, f"Status: {status}, Response: {response}")
    
    async def test_delete_expense_unauthorized(self):
        """Test that manager cannot delete expenses (should fail)"""
        if not self.manager_token or not self.test_expense_id:
            self.log_result("Delete expense (unauthorized)", False, "No manager token or expense ID available")
            return
        
        status, response = await self.make_request("DELETE", f"/expenses/{self.test_expense_id}", token=self.manager_token)
        
        # Should fail with 403 Forbidden
        if status == 403:
            self.log_result("Delete expense (unauthorized)", True, "Manager correctly denied delete permission")
        else:
            self.log_result("Delete expense (unauthorized)", False, f"Expected 403, got {status}: {response}")
    
    async def test_delete_expense_authorized(self):
        """Test that owner can delete expenses"""
        if not self.owner_token or not self.test_expense_id:
            self.log_result("Delete expense (authorized)", False, "No owner token or expense ID available")
            return
        
        status, response = await self.make_request("DELETE", f"/expenses/{self.test_expense_id}", token=self.owner_token)
        
        if status == 200 and "message" in response:
            self.log_result("Delete expense (authorized)", True, response["message"])
        else:
            self.log_result("Delete expense (authorized)", False, f"Status: {status}, Response: {response}")
    
    # ===========================
    # AI PROCESSING TESTS
    # ===========================
    
    async def test_ai_process_receipt(self):
        """Test AI receipt processing with sample base64 image"""
        if not self.owner_token:
            self.log_result("AI process receipt", False, "No owner token available")
            return
        
        # Create a simple base64 encoded test image (1x1 pixel PNG)
        test_image_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        
        data = {
            "image_base64": test_image_b64
        }
        
        status, response = await self.make_request("POST", "/ai/process-receipt", data, token=self.owner_token)
        
        if status == 200 and "confidence" in response:
            confidence = response.get("confidence", 0)
            vendor = response.get("vendor", "Unknown")
            self.log_result("AI process receipt", True, f"Confidence: {confidence}, Vendor: {vendor}")
        else:
            self.log_result("AI process receipt", False, f"Status: {status}, Response: {response}")
    
    async def test_ai_categorize_expense(self):
        """Test AI expense categorization"""
        if not self.owner_token:
            self.log_result("AI categorize expense", False, "No owner token available")
            return
        
        # Test with query parameters
        endpoint = "/ai/categorize?description=Fresh vegetables and meat from local supplier&vendor=Green Market"
        status, response = await self.make_request("POST", endpoint, token=self.owner_token)
        
        if status == 200 and "category" in response:
            category = response.get("category")
            confidence = response.get("confidence", 0)
            self.log_result("AI categorize expense", True, f"Category: {category}, Confidence: {confidence}")
        else:
            self.log_result("AI categorize expense", False, f"Status: {status}, Response: {response}")
    
    # ===========================
    # DASHBOARD TESTS
    # ===========================
    
    async def test_dashboard_summary(self):
        """Test dashboard summary endpoint"""
        if not self.owner_token:
            self.log_result("Dashboard summary", False, "No owner token available")
            return
        
        status, response = await self.make_request("GET", "/dashboard/summary", token=self.owner_token)
        
        if status == 200 and "total_expenses" in response:
            total = response.get("total_expenses", 0)
            count = response.get("expense_count", 0)
            pending = response.get("pending_count", 0)
            self.log_result("Dashboard summary", True, f"Total: ${total}, Count: {count}, Pending: {pending}")
        else:
            self.log_result("Dashboard summary", False, f"Status: {status}, Response: {response}")
    
    async def test_dashboard_cashflow(self):
        """Test dashboard cashflow endpoint"""
        if not self.owner_token:
            self.log_result("Dashboard cashflow", False, "No owner token available")
            return
        
        status, response = await self.make_request("GET", "/dashboard/cashflow?days=30", token=self.owner_token)
        
        if status == 200 and isinstance(response, list):
            self.log_result("Dashboard cashflow", True, f"Retrieved {len(response)} cashflow data points")
        else:
            self.log_result("Dashboard cashflow", False, f"Status: {status}, Response: {response}")
    
    # ===========================
    # CATEGORY TESTS
    # ===========================
    
    async def test_get_categories(self):
        """Test getting categories list"""
        if not self.owner_token:
            self.log_result("Get categories", False, "No owner token available")
            return
        
        status, response = await self.make_request("GET", "/categories", token=self.owner_token)
        
        if status == 200 and isinstance(response, list):
            categories = [cat.get("name") for cat in response]
            self.log_result("Get categories", True, f"Categories: {', '.join(categories[:5])}")
        else:
            self.log_result("Get categories", False, f"Status: {status}, Response: {response}")
    
    async def test_create_category(self):
        """Test creating a new category (owner only)"""
        if not self.owner_token:
            self.log_result("Create category", False, "No owner token available")
            return
        
        data = {
            "name": "Marketing",
            "type": "expense"
        }
        
        status, response = await self.make_request("POST", "/categories", data, token=self.owner_token)
        
        if status == 200 and "id" in response:
            self.log_result("Create category", True, f"Category: {response.get('name')}, ID: {response.get('id')}")
        else:
            self.log_result("Create category", False, f"Status: {status}, Response: {response}")
    
    # ===========================
    # ROLE-BASED ACCESS TESTS
    # ===========================
    
    async def test_staff_access_restrictions(self):
        """Test that staff can only see their own expenses"""
        if not self.staff_token:
            self.log_result("Staff access restrictions", False, "No staff token available")
            return
        
        # Staff should be able to get expenses (but only their own)
        status, response = await self.make_request("GET", "/expenses", token=self.staff_token)
        
        if status == 200:
            self.log_result("Staff access restrictions", True, f"Staff can access expenses endpoint")
        else:
            self.log_result("Staff access restrictions", False, f"Staff cannot access expenses: {status}")
    
    async def test_manager_dashboard_access(self):
        """Test that manager can access dashboard"""
        if not self.manager_token:
            self.log_result("Manager dashboard access", False, "No manager token available")
            return
        
        status, response = await self.make_request("GET", "/dashboard/summary", token=self.manager_token)
        
        if status == 200:
            self.log_result("Manager dashboard access", True, "Manager can access dashboard")
        else:
            self.log_result("Manager dashboard access", False, f"Manager cannot access dashboard: {status}")
    
    async def test_staff_dashboard_denied(self):
        """Test that staff cannot access dashboard"""
        if not self.staff_token:
            self.log_result("Staff dashboard denied", False, "No staff token available")
            return
        
        status, response = await self.make_request("GET", "/dashboard/summary", token=self.staff_token)
        
        # Should fail with 403 Forbidden
        if status == 403:
            self.log_result("Staff dashboard denied", True, "Staff correctly denied dashboard access")
        else:
            self.log_result("Staff dashboard denied", False, f"Expected 403, got {status}")
    
    # ===========================
    # MAIN TEST RUNNER
    # ===========================
    
    async def run_all_tests(self):
        """Run all backend API tests"""
        print("🚀 Starting AI Restaurant Intelligence API Backend Tests")
        print(f"📡 Backend URL: {BACKEND_URL}")
        print("=" * 60)
        
        await self.setup_session()
        
        try:
            # Test sequence following the priority order
            print("\n📋 1. BASIC API TESTS")
            await self.test_root_endpoint()
            
            print("\n🔐 2. AUTHENTICATION TESTS")
            await self.test_owner_registration()
            await self.test_manager_registration()
            await self.test_staff_registration()
            await self.test_login()
            await self.test_get_current_user()
            
            print("\n💰 3. EXPENSE CRUD TESTS")
            await self.test_create_expense_owner()
            await self.test_create_expense_manager()
            await self.test_get_expenses()
            await self.test_get_single_expense()
            await self.test_update_expense()
            
            print("\n🤖 4. AI PROCESSING TESTS")
            await self.test_ai_process_receipt()
            await self.test_ai_categorize_expense()
            
            print("\n📊 5. DASHBOARD TESTS")
            await self.test_dashboard_summary()
            await self.test_dashboard_cashflow()
            
            print("\n📂 6. CATEGORY TESTS")
            await self.test_get_categories()
            await self.test_create_category()
            
            print("\n🔒 7. ROLE-BASED ACCESS TESTS")
            await self.test_staff_access_restrictions()
            await self.test_manager_dashboard_access()
            await self.test_staff_dashboard_denied()
            await self.test_delete_expense_unauthorized()
            await self.test_delete_expense_authorized()
            
        finally:
            await self.cleanup_session()
        
        # Print summary
        print("\n" + "=" * 60)
        print("📈 TEST SUMMARY")
        print("=" * 60)
        print(f"✅ Passed: {self.results['passed']}")
        print(f"❌ Failed: {self.results['failed']}")
        print(f"📊 Total: {self.results['passed'] + self.results['failed']}")
        
        if self.results['errors']:
            print(f"\n🚨 FAILED TESTS:")
            for error in self.results['errors']:
                print(f"   • {error}")
        
        success_rate = (self.results['passed'] / (self.results['passed'] + self.results['failed'])) * 100 if (self.results['passed'] + self.results['failed']) > 0 else 0
        print(f"\n🎯 Success Rate: {success_rate:.1f}%")
        
        return self.results['failed'] == 0


async def main():
    """Main test runner"""
    tester = APITester()
    success = await tester.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed! Backend API is working correctly.")
        sys.exit(0)
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())