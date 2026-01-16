#!/usr/bin/env python3
"""
SecureLAN System Test Script
Tests all API endpoints to verify system functionality
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8443"

# Test results
tests_passed = 0
tests_failed = 0

def test_endpoint(method, endpoint, data=None, headers=None, expect_status=200):
    """Test an API endpoint"""
    global tests_passed, tests_failed
    
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            response = requests.post(url, json=data, headers=headers)
        else:
            return
        
        if response.status_code == expect_status:
            tests_passed += 1
            print(f"✓ {method} {endpoint} - {response.status_code}")
            return response.json() if response.text else None
        else:
            tests_failed += 1
            print(f"✗ {method} {endpoint} - Expected {expect_status}, got {response.status_code}")
            print(f"  Response: {response.text[:200]}")
            return None
    except Exception as e:
        tests_failed += 1
        print(f"✗ {method} {endpoint} - {e}")
        return None


def main():
    """Run all tests"""
    
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║           SecureLAN System Test Suite                         ║
    ║           Running endpoint verification tests...              ║
    ╚═══════════════════════════════════════════════════════════════╝
    """)
    
    print("[1/5] Testing Health Endpoints...")
    test_endpoint("GET", "/health", expect_status=200)
    test_endpoint("GET", "/", expect_status=200)
    
    print("\n[2/5] Testing Authentication Endpoints...")
    
    # Test login
    login_data = {
        "username": "master",
        "password": "master123",
        "device_id": "TEST_DEVICE_001"
    }
    
    login_response = test_endpoint(
        "POST", 
        "/api/auth/login", 
        data=login_data, 
        expect_status=200
    )
    
    token = None
    if login_response and "session_token" in login_response:
        token = login_response["session_token"]
        print(f"  ✓ Session token obtained: {token[:20]}...")
    
    if not token:
        print("✗ Failed to obtain session token - stopping tests")
        return
    
    auth_header = {"Authorization": f"Bearer {token}"}
    
    print("\n[3/5] Testing User Endpoints...")
    test_endpoint("GET", "/api/users", headers=auth_header, expect_status=200)
    test_endpoint("GET", "/api/users/1", headers=auth_header, expect_status=200)
    test_endpoint("GET", "/api/users/status/online", headers=auth_header, expect_status=200)
    
    print("\n[4/5] Testing Message Endpoints...")
    test_endpoint("GET", "/api/messages", headers=auth_header, expect_status=200)
    
    print("\n[5/5] Testing File Endpoints...")
    test_endpoint("GET", "/api/files", headers=auth_header, expect_status=200)
    
    # Summary
    print(f"""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                     Test Summary                              ║
    ║                                                               ║
    ║  Passed: {tests_passed:<3} ✓                                    ║
    ║  Failed: {tests_failed:<3} ✗                                    ║
    ║  Total:  {tests_passed + tests_failed:<3}                                    ║
    ║                                                               ║
    """)
    
    if tests_failed == 0:
        print("  ✅ All tests passed! System is functional.")
    else:
        print("  ⚠️  Some tests failed. Check logs above.")
    
    print("    ╚═══════════════════════════════════════════════════════════════╝\n")


if __name__ == "__main__":
    main()
