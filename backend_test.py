#!/usr/bin/env python3
"""
Backend API Testing for UI/UX Designer Portfolio Contact Form
Tests the contact form endpoints as specified in the review request.
"""

import requests
import json
import sys
from datetime import datetime
import time

# Get backend URL from frontend .env file
def get_backend_url():
    try:
        with open('/app/frontend/.env', 'r') as f:
            for line in f:
                if line.startswith('REACT_APP_BACKEND_URL='):
                    return line.split('=', 1)[1].strip()
    except Exception as e:
        print(f"Error reading frontend .env: {e}")
        return "http://localhost:8001"
    return "http://localhost:8001"

BASE_URL = get_backend_url()
print(f"Testing backend at: {BASE_URL}")

class TestResults:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
    
    def add_pass(self, test_name):
        self.passed += 1
        print(f"✅ PASS: {test_name}")
    
    def add_fail(self, test_name, error):
        self.failed += 1
        self.errors.append(f"{test_name}: {error}")
        print(f"❌ FAIL: {test_name} - {error}")
    
    def summary(self):
        total = self.passed + self.failed
        print(f"\n{'='*60}")
        print(f"TEST SUMMARY: {self.passed}/{total} tests passed")
        if self.errors:
            print(f"\nFAILED TESTS:")
            for error in self.errors:
                print(f"  - {error}")
        print(f"{'='*60}")
        return self.failed == 0

def test_health_check(results):
    """Test GET /api/ - Health check endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("message") == "Hello World":
                results.add_pass("Health check endpoint")
            else:
                results.add_fail("Health check endpoint", f"Expected 'Hello World', got: {data}")
        else:
            results.add_fail("Health check endpoint", f"Status code: {response.status_code}")
            
    except Exception as e:
        results.add_fail("Health check endpoint", f"Request failed: {str(e)}")

def test_contact_post_valid(results):
    """Test POST /api/contact with valid data"""
    valid_data = {
        "name": "John Doe",
        "email": "john@example.com",
        "message": "I'm interested in discussing a UI/UX project for my startup."
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/contact", json=valid_data, timeout=10)
        
        if response.status_code == 201:
            data = response.json()
            
            # Check response structure
            if data.get("success") == True:
                if "data" in data and data["data"]:
                    submission = data["data"]
                    required_fields = ["id", "name", "email", "message", "created_at"]
                    missing_fields = [field for field in required_fields if field not in submission]
                    
                    if not missing_fields:
                        # Verify data matches input
                        if (submission["name"] == valid_data["name"] and 
                            submission["email"] == valid_data["email"] and 
                            submission["message"] == valid_data["message"]):
                            results.add_pass("POST /api/contact with valid data")
                        else:
                            results.add_fail("POST /api/contact with valid data", "Response data doesn't match input")
                    else:
                        results.add_fail("POST /api/contact with valid data", f"Missing fields: {missing_fields}")
                else:
                    results.add_fail("POST /api/contact with valid data", "No data field in response")
            else:
                results.add_fail("POST /api/contact with valid data", f"success field is not true: {data}")
        else:
            results.add_fail("POST /api/contact with valid data", f"Status code: {response.status_code}, Response: {response.text}")
            
    except Exception as e:
        results.add_fail("POST /api/contact with valid data", f"Request failed: {str(e)}")

def test_contact_post_invalid_email(results):
    """Test POST /api/contact with invalid email format"""
    invalid_data = {
        "name": "John Doe",
        "email": "invalid-email",
        "message": "This should fail due to invalid email format."
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/contact", json=invalid_data, timeout=10)
        
        if response.status_code == 422:  # Validation error
            results.add_pass("POST /api/contact with invalid email")
        elif response.status_code == 400:  # Bad request
            results.add_pass("POST /api/contact with invalid email")
        else:
            results.add_fail("POST /api/contact with invalid email", 
                           f"Expected 422 or 400, got {response.status_code}: {response.text}")
            
    except Exception as e:
        results.add_fail("POST /api/contact with invalid email", f"Request failed: {str(e)}")

def test_contact_post_empty_name(results):
    """Test POST /api/contact with empty name"""
    invalid_data = {
        "name": "",
        "email": "john@example.com",
        "message": "This should fail due to empty name."
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/contact", json=invalid_data, timeout=10)
        
        if response.status_code == 422:  # Validation error
            results.add_pass("POST /api/contact with empty name")
        elif response.status_code == 400:  # Bad request
            results.add_pass("POST /api/contact with empty name")
        else:
            results.add_fail("POST /api/contact with empty name", 
                           f"Expected 422 or 400, got {response.status_code}: {response.text}")
            
    except Exception as e:
        results.add_fail("POST /api/contact with empty name", f"Request failed: {str(e)}")

def test_contact_post_short_message(results):
    """Test POST /api/contact with message too short (less than 10 chars)"""
    invalid_data = {
        "name": "John Doe",
        "email": "john@example.com",
        "message": "Short"  # Only 5 characters
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/contact", json=invalid_data, timeout=10)
        
        if response.status_code == 422:  # Validation error
            results.add_pass("POST /api/contact with short message")
        elif response.status_code == 400:  # Bad request
            results.add_pass("POST /api/contact with short message")
        else:
            results.add_fail("POST /api/contact with short message", 
                           f"Expected 422 or 400, got {response.status_code}: {response.text}")
            
    except Exception as e:
        results.add_fail("POST /api/contact with short message", f"Request failed: {str(e)}")

def test_contact_get_submissions(results):
    """Test GET /api/contact - Get all submissions"""
    try:
        # First, create a test submission to ensure we have data
        test_data = {
            "name": "Test User",
            "email": "test@example.com",
            "message": "This is a test message for the GET endpoint verification."
        }
        
        # Create submission
        post_response = requests.post(f"{BASE_URL}/api/contact", json=test_data, timeout=10)
        if post_response.status_code != 201:
            results.add_fail("GET /api/contact setup", f"Failed to create test submission: {post_response.status_code}")
            return
        
        # Small delay to ensure data is persisted
        time.sleep(0.5)
        
        # Now test GET endpoint
        response = requests.get(f"{BASE_URL}/api/contact", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check response structure
            if data.get("success") == True:
                if "data" in data and "total" in data:
                    submissions = data["data"]
                    total = data["total"]
                    
                    if isinstance(submissions, list):
                        if len(submissions) > 0:
                            # Check if data is sorted by newest first (created_at descending)
                            if len(submissions) > 1:
                                first_created = submissions[0].get("created_at")
                                second_created = submissions[1].get("created_at")
                                if first_created and second_created:
                                    if first_created >= second_created:
                                        results.add_pass("GET /api/contact - submissions sorted correctly")
                                    else:
                                        results.add_fail("GET /api/contact", "Submissions not sorted by newest first")
                                else:
                                    results.add_pass("GET /api/contact - basic structure correct")
                            else:
                                results.add_pass("GET /api/contact - basic structure correct")
                            
                            # Verify total count matches array length
                            if total == len(submissions):
                                results.add_pass("GET /api/contact - total count matches")
                            else:
                                results.add_fail("GET /api/contact", f"Total count {total} doesn't match array length {len(submissions)}")
                        else:
                            results.add_pass("GET /api/contact - empty list returned")
                    else:
                        results.add_fail("GET /api/contact", "Data field is not a list")
                else:
                    results.add_fail("GET /api/contact", "Missing data or total fields")
            else:
                results.add_fail("GET /api/contact", f"success field is not true: {data}")
        else:
            results.add_fail("GET /api/contact", f"Status code: {response.status_code}, Response: {response.text}")
            
    except Exception as e:
        results.add_fail("GET /api/contact", f"Request failed: {str(e)}")

def main():
    print("Starting Backend API Tests for Contact Form")
    print(f"Target URL: {BASE_URL}")
    print("="*60)
    
    results = TestResults()
    
    # Run all tests
    test_health_check(results)
    test_contact_post_valid(results)
    test_contact_post_invalid_email(results)
    test_contact_post_empty_name(results)
    test_contact_post_short_message(results)
    test_contact_get_submissions(results)
    
    # Print summary
    success = results.summary()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()