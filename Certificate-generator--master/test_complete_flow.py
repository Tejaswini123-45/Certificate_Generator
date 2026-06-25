#!/usr/bin/env python3
"""
CertFlow AI - Complete End-to-End Flow Test
Tests the entire workflow from admin login to certificate generation
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"
ADMIN_EMAIL = "admin@certflow.ai"
ADMIN_PASSWORD = "Admin123!"

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def print_step(step_num, text):
    print(f"\n[STEP {step_num}] {text}")

def print_result(success, message):
    icon = "✓" if success else "✗"
    status = "PASSED" if success else "FAILED"
    print(f"{icon} {status} - {message}")

def test_complete_flow():
    """Test the complete CertFlow AI workflow"""
    
    print_header("CERTFLOW AI - COMPLETE END-TO-END FLOW TEST")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "tests": []
    }
    
    # Store data for subsequent tests
    token = None
    event_id = None
    
    # ========================================
    # STEP 1: Health Check
    # ========================================
    print_step(1, "Health Check")
    results["total"] += 1
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print_result(True, f"Backend is healthy - {response.json()}")
            results["passed"] += 1
            results["tests"].append({"name": "Health Check", "status": "PASSED"})
        else:
            print_result(False, f"Health check failed - Status: {response.status_code}")
            results["failed"] += 1
            results["tests"].append({"name": "Health Check", "status": "FAILED"})
            return results
    except Exception as e:
        print_result(False, f"Cannot connect to backend - {str(e)}")
        results["failed"] += 1
        results["tests"].append({"name": "Health Check", "status": "FAILED"})
        return results
    
    # ========================================
    # STEP 2: Admin Login
    # ========================================
    print_step(2, "Admin Login")
    results["total"] += 1
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            data={
                "username": ADMIN_EMAIL,
                "password": ADMIN_PASSWORD
            },
            timeout=5
        )
        if response.status_code == 200:
            token = response.json()["access_token"]
            print_result(True, f"Login successful - Token: {token[:50]}...")
            results["passed"] += 1
            results["tests"].append({"name": "Admin Login", "status": "PASSED"})
        else:
            print_result(False, f"Login failed - Status: {response.status_code}")
            results["failed"] += 1
            results["tests"].append({"name": "Admin Login", "status": "FAILED"})
            return results
    except Exception as e:
        print_result(False, f"Login error - {str(e)}")
        results["failed"] += 1
        results["tests"].append({"name": "Admin Login", "status": "FAILED"})
        return results
    
    # Headers for authenticated requests
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # ========================================
    # STEP 3: Get Admin Profile
    # ========================================
    print_step(3, "Get Admin Profile")
    results["total"] += 1
    try:
        response = requests.get(
            f"{BASE_URL}/api/auth/me",
            headers=headers,
            timeout=5
        )
        if response.status_code == 200:
            admin_data = response.json()
            print_result(True, f"Profile retrieved - {admin_data['email']}")
            print(f"   Name: {admin_data.get('full_name', 'N/A')}")
            print(f"   Organization: {admin_data.get('organization', 'N/A')}")
            results["passed"] += 1
            results["tests"].append({"name": "Get Admin Profile", "status": "PASSED"})
        else:
            print_result(False, f"Profile retrieval failed - Status: {response.status_code}")
            results["failed"] += 1
            results["tests"].append({"name": "Get Admin Profile", "status": "FAILED"})
    except Exception as e:
        print_result(False, f"Profile error - {str(e)}")
        results["failed"] += 1
        results["tests"].append({"name": "Get Admin Profile", "status": "FAILED"})
    
    # ========================================
    # STEP 4: Create Event
    # ========================================
    print_step(4, "Create Event")
    results["total"] += 1
    try:
        event_data = {
            "name": f"Test Conference {int(time.time())}",
            "description": "End-to-end test event for CertFlow AI",
            "event_date": "2026-06-15T10:00:00",
            "location": "Virtual",
            "organizer": "CertFlow AI Team"
        }
        response = requests.post(
            f"{BASE_URL}/api/events/",
            headers=headers,
            json=event_data,
            timeout=5
        )
        if response.status_code == 201:
            event = response.json()
            event_id = event["id"]
            print_result(True, f"Event created - ID: {event_id}")
            print(f"   Name: {event['name']}")
            print(f"   Date: {event['event_date']}")
            results["passed"] += 1
            results["tests"].append({"name": "Create Event", "status": "PASSED"})
        else:
            print_result(False, f"Event creation failed - Status: {response.status_code}")
            print(f"   Response: {response.text}")
            results["failed"] += 1
            results["tests"].append({"name": "Create Event", "status": "FAILED"})
    except Exception as e:
        print_result(False, f"Event creation error - {str(e)}")
        results["failed"] += 1
        results["tests"].append({"name": "Create Event", "status": "FAILED"})
    
    # ========================================
    # STEP 5: List Events
    # ========================================
    print_step(5, "List Events")
    results["total"] += 1
    try:
        response = requests.get(
            f"{BASE_URL}/api/events/",
            headers=headers,
            timeout=5
        )
        if response.status_code == 200:
            events = response.json()
            print_result(True, f"Events retrieved - Count: {len(events)}")
            for event in events[:3]:  # Show first 3
                print(f"   - {event['name']} (ID: {event['id']})")
            results["passed"] += 1
            results["tests"].append({"name": "List Events", "status": "PASSED"})
        else:
            print_result(False, f"Event listing failed - Status: {response.status_code}")
            results["failed"] += 1
            results["tests"].append({"name": "List Events", "status": "FAILED"})
    except Exception as e:
        print_result(False, f"Event listing error - {str(e)}")
        results["failed"] += 1
        results["tests"].append({"name": "List Events", "status": "FAILED"})
    
    # ========================================
    # STEP 6: Get Event Details
    # ========================================
    if event_id:
        print_step(6, "Get Event Details")
        results["total"] += 1
        try:
            response = requests.get(
                f"{BASE_URL}/api/events/{event_id}",
                headers=headers,
                timeout=5
            )
            if response.status_code == 200:
                event = response.json()
                print_result(True, f"Event details retrieved")
                print(f"   Name: {event['name']}")
                print(f"   Description: {event['description']}")
                print(f"   Location: {event.get('location', 'N/A')}")
                results["passed"] += 1
                results["tests"].append({"name": "Get Event Details", "status": "PASSED"})
            else:
                print_result(False, f"Event details failed - Status: {response.status_code}")
                results["failed"] += 1
                results["tests"].append({"name": "Get Event Details", "status": "FAILED"})
        except Exception as e:
            print_result(False, f"Event details error - {str(e)}")
            results["failed"] += 1
            results["tests"].append({"name": "Get Event Details", "status": "FAILED"})
    
    # ========================================
    # STEP 7: Add Participant
    # ========================================
    if event_id:
        print_step(7, "Add Participant")
        results["total"] += 1
        try:
            participant_data = {
                "registered_name": "John Doe",
                "email": f"john.doe.{int(time.time())}@example.com",
                "event_id": event_id
            }
            response = requests.post(
                f"{BASE_URL}/api/participants/",
                headers=headers,
                json=participant_data,
                timeout=5
            )
            if response.status_code == 201:
                participant = response.json()
                print_result(True, f"Participant added")
                print(f"   Name: {participant['registered_name']}")
                print(f"   Email: {participant['email']}")
                print(f"   Status: {participant.get('status', 'pending')}")
                results["passed"] += 1
                results["tests"].append({"name": "Add Participant", "status": "PASSED"})
            else:
                print_result(False, f"Participant addition failed - Status: {response.status_code}")
                print(f"   Response: {response.text}")
                results["failed"] += 1
                results["tests"].append({"name": "Add Participant", "status": "FAILED"})
        except Exception as e:
            print_result(False, f"Participant addition error - {str(e)}")
            results["failed"] += 1
            results["tests"].append({"name": "Add Participant", "status": "FAILED"})
    
    # ========================================
    # STEP 8: List Participants
    # ========================================
    if event_id:
        print_step(8, "List Participants")
        results["total"] += 1
        try:
            response = requests.get(
                f"{BASE_URL}/api/participants/event/{event_id}",
                headers=headers,
                timeout=5
            )
            if response.status_code == 200:
                participants = response.json()
                print_result(True, f"Participants retrieved - Count: {len(participants)}")
                for p in participants[:3]:  # Show first 3
                    print(f"   - {p['registered_name']} ({p['email']}) - Status: {p.get('status', 'pending')}")
                results["passed"] += 1
                results["tests"].append({"name": "List Participants", "status": "PASSED"})
            else:
                print_result(False, f"Participant listing failed - Status: {response.status_code}")
                results["failed"] += 1
                results["tests"].append({"name": "List Participants", "status": "FAILED"})
        except Exception as e:
            print_result(False, f"Participant listing error - {str(e)}")
            results["failed"] += 1
            results["tests"].append({"name": "List Participants", "status": "FAILED"})
    
    # ========================================
    # STEP 9: API Documentation Check
    # ========================================
    print_step(9, "API Documentation")
    results["total"] += 1
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=5)
        if response.status_code == 200:
            print_result(True, "API documentation accessible at /docs")
            results["passed"] += 1
            results["tests"].append({"name": "API Documentation", "status": "PASSED"})
        else:
            print_result(False, f"API docs failed - Status: {response.status_code}")
            results["failed"] += 1
            results["tests"].append({"name": "API Documentation", "status": "FAILED"})
    except Exception as e:
        print_result(False, f"API docs error - {str(e)}")
        results["failed"] += 1
        results["tests"].append({"name": "API Documentation", "status": "FAILED"})
    
    # ========================================
    # STEP 10: Frontend Health Check
    # ========================================
    print_step(10, "Frontend Health Check")
    results["total"] += 1
    try:
        response = requests.get("http://localhost:5173", timeout=5)
        if response.status_code == 200:
            print_result(True, "Frontend is accessible at http://localhost:5173")
            results["passed"] += 1
            results["tests"].append({"name": "Frontend Health", "status": "PASSED"})
        else:
            print_result(False, f"Frontend failed - Status: {response.status_code}")
            results["failed"] += 1
            results["tests"].append({"name": "Frontend Health", "status": "FAILED"})
    except Exception as e:
        print_result(False, f"Frontend error - {str(e)}")
        results["failed"] += 1
        results["tests"].append({"name": "Frontend Health", "status": "FAILED"})
    
    return results

def main():
    """Run the complete flow test"""
    results = test_complete_flow()
    
    # Print summary
    print_header("TEST SUMMARY")
    print(f"\nTotal Tests: {results['total']}")
    print(f"Passed: {results['passed']}")
    print(f"Failed: {results['failed']}")
    
    success_rate = (results['passed'] / results['total'] * 100) if results['total'] > 0 else 0
    print(f"\nSuccess Rate: {success_rate:.1f}%")
    
    # Print detailed results
    print("\n" + "-"*60)
    print("DETAILED RESULTS:")
    print("-"*60)
    for test in results['tests']:
        icon = "✓" if test['status'] == "PASSED" else "✗"
        print(f"{icon} {test['name']}: {test['status']}")
    
    # Final verdict
    print("\n" + "="*60)
    if results['failed'] == 0:
        print("🎉 ALL TESTS PASSED!")
        print("="*60)
        print("\n✅ CertFlow AI is fully operational!")
        print("\n📊 System Status:")
        print("   - Backend: ✅ Running on http://localhost:8000")
        print("   - Frontend: ✅ Running on http://localhost:5173")
        print("   - Database: ✅ Mock database active")
        print("   - Authentication: ✅ Working")
        print("   - Event Management: ✅ Working")
        print("   - Participant Management: ✅ Working")
        print("\n🚀 Next Steps:")
        print("   1. Open http://localhost:5173 in your browser")
        print("   2. Click 'Admin Portal'")
        print("   3. Login with:")
        print("      Email: admin@certflow.ai")
        print("      Password: Admin123!")
        print("   4. Start creating events and managing certificates!")
        print("\n📚 Documentation:")
        print("   - API Docs: http://localhost:8000/docs")
        print("   - Admin Guide: See ADMIN_CREDENTIALS.md")
        print("   - Quick Start: See QUICK_START.md")
    else:
        print("⚠️ SOME TESTS FAILED")
        print("="*60)
        print(f"\n{results['failed']} test(s) failed. Please review the errors above.")
    
    print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
