#!/usr/bin/env python3
"""
Comprehensive API Testing Script for CertFlow AI
Tests all endpoints and flows
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_test(name, passed, details=""):
    status = f"{Colors.GREEN}✓ PASSED{Colors.END}" if passed else f"{Colors.RED}✗ FAILED{Colors.END}"
    print(f"{status} - {name}")
    if details:
        print(f"  {details}")

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        passed = response.status_code == 200 and response.json().get("status") == "healthy"
        print_test("Health Check", passed, f"Status: {response.status_code}")
        return passed
    except Exception as e:
        print_test("Health Check", False, str(e))
        return False

def test_admin_registration():
    """Test admin registration"""
    try:
        data = {
            "email": f"admin_{datetime.now().timestamp()}@certflow.ai",
            "password": "SecurePass123!",
            "full_name": "Test Admin",
            "organization": "CertFlow AI"
        }
        response = requests.post(f"{API_URL}/auth/register", json=data)
        passed = response.status_code == 201
        print_test("Admin Registration", passed, f"Status: {response.status_code}, Response: {response.text[:100]}")
        return passed, data if passed else (False, None)
    except Exception as e:
        print_test("Admin Registration", False, str(e))
        return False, None

def test_admin_login(email, password):
    """Test admin login"""
    try:
        data = {
            "username": email,
            "password": password
        }
        response = requests.post(f"{API_URL}/auth/login", data=data)
        passed = response.status_code == 200
        token = response.json().get("access_token") if passed else None
        print_test("Admin Login", passed, f"Status: {response.status_code}, Token: {token[:20] if token else 'None'}...")
        return passed, token
    except Exception as e:
        print_test("Admin Login", False, str(e))
        return False, None

def test_get_admin_info(token):
    """Test get admin info"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{API_URL}/auth/me", headers=headers)
        passed = response.status_code == 200
        print_test("Get Admin Info", passed, f"Status: {response.status_code}")
        return passed
    except Exception as e:
        print_test("Get Admin Info", False, str(e))
        return False

def test_create_event(token):
    """Test create event"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        data = {
            "name": "Test Event 2024",
            "description": "Test event for QA",
            "event_date": datetime.now().isoformat()
        }
        response = requests.post(f"{API_URL}/events/", json=data, headers=headers)
        passed = response.status_code == 201
        event_id = response.json().get("id") if passed else None
        print_test("Create Event", passed, f"Status: {response.status_code}, Event ID: {event_id}")
        return passed, event_id
    except Exception as e:
        print_test("Create Event", False, str(e))
        return False, None

def test_list_events(token):
    """Test list events"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{API_URL}/events/", headers=headers)
        passed = response.status_code == 200
        count = len(response.json()) if passed else 0
        print_test("List Events", passed, f"Status: {response.status_code}, Count: {count}")
        return passed
    except Exception as e:
        print_test("List Events", False, str(e))
        return False

def run_all_tests():
    """Run all tests"""
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}CERTFLOW AI - COMPREHENSIVE API TESTING{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}\n")
    
    results = {
        "total": 0,
        "passed": 0,
        "failed": 0
    }
    
    # Test 1: Health Check
    results["total"] += 1
    if test_health():
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test 2: Admin Registration
    results["total"] += 1
    reg_passed, admin_data = test_admin_registration()
    if reg_passed:
        results["passed"] += 1
    else:
        results["failed"] += 1
        print(f"\n{Colors.RED}Cannot continue tests without admin registration{Colors.END}\n")
        print_summary(results)
        return
    
    # Test 3: Admin Login
    results["total"] += 1
    login_passed, token = test_admin_login(admin_data["email"], admin_data["password"])
    if login_passed:
        results["passed"] += 1
    else:
        results["failed"] += 1
        print(f"\n{Colors.RED}Cannot continue tests without login{Colors.END}\n")
        print_summary(results)
        return
    
    # Test 4: Get Admin Info
    results["total"] += 1
    if test_get_admin_info(token):
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test 5: Create Event
    results["total"] += 1
    event_passed, event_id = test_create_event(token)
    if event_passed:
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test 6: List Events
    results["total"] += 1
    if test_list_events(token):
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    print_summary(results)

def print_summary(results):
    """Print test summary"""
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}TEST SUMMARY{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"Total Tests: {results['total']}")
    print(f"{Colors.GREEN}Passed: {results['passed']}{Colors.END}")
    print(f"{Colors.RED}Failed: {results['failed']}{Colors.END}")
    
    percentage = (results['passed'] / results['total'] * 100) if results['total'] > 0 else 0
    print(f"\nSuccess Rate: {percentage:.1f}%")
    
    if percentage == 100:
        print(f"\n{Colors.GREEN}🎉 ALL TESTS PASSED!{Colors.END}\n")
    elif percentage >= 80:
        print(f"\n{Colors.YELLOW}⚠️  MOST TESTS PASSED{Colors.END}\n")
    else:
        print(f"\n{Colors.RED}❌ CRITICAL FAILURES{Colors.END}\n")

if __name__ == "__main__":
    run_all_tests()
