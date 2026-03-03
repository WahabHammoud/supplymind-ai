"""
Comprehensive AI Services Test Script
Tests all AI endpoints and services end-to-end
"""
import requests
import json
import sys
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000"

def print_header(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def print_result(test_name, success, message=""):
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status} - {test_name}")
    if message:
        print(f"   {message}")

def test_health_check():
    print_header("1. Health Check")
    try:
        response = requests.get(f"{BASE_URL}/api/health/")
        success = response.status_code == 200
        print_result("API Health Check", success, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("API Health Check", False, str(e))
        return False

def test_copilot_health():
    print_header("2. AI Copilot Health")
    try:
        response = requests.get(f"{BASE_URL}/api/ai/copilot/health/")
        success = response.status_code == 200
        if success:
            data = response.json()
            print_result("Copilot Health Check", success, f"Status: {data.get('status', 'unknown')}")
            print(f"   Services: {json.dumps(data.get('services', {}), indent=2)}")
        else:
            print_result("Copilot Health Check", False, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("Copilot Health Check", False, str(e))
        return False

def test_copilot_chat():
    print_header("3. AI Copilot Chat")
    try:
        # Test basic chat with enhanced endpoint
        payload = {"query": "What is my current inventory status?"}
        response = requests.post(f"{BASE_URL}/api/ai/copilot/chat/", json=payload)
        success = response.status_code == 200
        
        if success:
            data = response.json()
            print_result("Copilot Chat", success)
            print(f"   Response: {data.get('response', '')[:100]}...")
            print(f"   Session ID: {data.get('session_id', 'N/A')}")
            return data.get('session_id')
        else:
            print_result("Copilot Chat", False, f"Status: {response.status_code}")
            return None
    except Exception as e:
        print_result("Copilot Chat", False, str(e))
        return None

def test_copilot_sessions():
    print_header("4. AI Copilot Sessions")
    try:
        response = requests.get(f"{BASE_URL}/api/ai/copilot/sessions/")
        success = response.status_code == 200
        
        if success:
            data = response.json()
            print_result("Get Sessions", success, f"Total sessions: {data.get('total', 0)}")
        else:
            print_result("Get Sessions", False, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("Get Sessions", False, str(e))
        return False

def test_copilot_export(session_id):
    print_header("5. AI Copilot Export")
    if not session_id:
        print_result("Export Chat", False, "No session ID available")
        return False
    
    try:
        payload = {"session_id": session_id}
        response = requests.post(f"{BASE_URL}/api/ai/copilot/export/", json=payload)
        success = response.status_code == 200
        
        if success:
            data = response.json()
            print_result("Export Chat", success, f"Messages: {data.get('export_metadata', {}).get('total_messages', 0)}")
        else:
            print_result("Export Chat", False, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("Export Chat", False, str(e))
        return False

def test_demand_forecasts():
    print_header("6. Demand Forecasts")
    try:
        response = requests.get(f"{BASE_URL}/api/ai/forecasts/")
        success = response.status_code == 200
        
        if success:
            data = response.json()
            forecasts = data.get('forecasts', [])
            print_result("Get Forecasts", success, f"Total forecasts: {len(forecasts)}")
            if forecasts:
                print(f"   Sample: {forecasts[0] if forecasts else 'No data'}")
        else:
            print_result("Get Forecasts", False, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("Get Forecasts", False, str(e))
        return False

def test_risk_assessment():
    print_header("7. Risk Assessment")
    try:
        response = requests.get(f"{BASE_URL}/api/ai/risks/")
        success = response.status_code == 200
        
        if success:
            data = response.json()
            risks = data.get('risks', [])
            print_result("Get Risks", success, f"Total risks: {len(risks)}")
            if risks:
                print(f"   Sample: {risks[0] if risks else 'No data'}")
        else:
            print_result("Get Risks", False, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("Get Risks", False, str(e))
        return False

def test_anomaly_detection():
    print_header("8. Anomaly Detection")
    try:
        response = requests.get(f"{BASE_URL}/api/ai/anomalies/")
        success = response.status_code == 200
        
        if success:
            data = response.json()
            anomalies = data.get('anomalies', [])
            print_result("Get Anomalies", success, f"Total anomalies: {len(anomalies)}")
            if anomalies:
                print(f"   Sample: {anomalies[0] if anomalies else 'No data'}")
        else:
            print_result("Get Anomalies", False, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("Get Anomalies", False, str(e))
        return False

def test_dashboard_data():
    print_header("9. Dashboard Data")
    try:
        response = requests.get(f"{BASE_URL}/api/core/dashboard/")
        success = response.status_code == 200
        
        if success:
            data = response.json()
            print_result("Get Dashboard Data", success)
            print(f"   Keys: {list(data.keys())}")
        else:
            print_result("Get Dashboard Data", False, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("Get Dashboard Data", False, str(e))
        return False

def run_all_tests():
    print("\n" + "🚀" * 30)
    print("   SUPPLYMIND AI - COMPREHENSIVE TEST SUITE")
    print("   Testing All AI Services & Endpoints")
    print("🚀" * 30)
    
    results = []
    
    # Run all tests
    results.append(("Health Check", test_health_check()))
    results.append(("Copilot Health", test_copilot_health()))
    session_id = test_copilot_chat()
    results.append(("Copilot Chat", session_id is not None))
    results.append(("Copilot Sessions", test_copilot_sessions()))
    results.append(("Copilot Export", test_copilot_export(session_id)))
    results.append(("Demand Forecasts", test_demand_forecasts()))
    results.append(("Risk Assessment", test_risk_assessment()))
    results.append(("Anomaly Detection", test_anomaly_detection()))
    results.append(("Dashboard Data", test_dashboard_data()))
    
    # Print summary
    print_header("TEST SUMMARY")
    total = len(results)
    passed = sum(1 for _, success in results if success)
    failed = total - passed
    
    print(f"\nTotal Tests: {total}")
    print(f"Passed: {passed} ✅")
    print(f"Failed: {failed} ❌")
    print(f"Success Rate: {(passed/total)*100:.1f}%")
    
    print("\nDetailed Results:")
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  {status} - {test_name}")
    
    print("\n" + "=" * 60)
    if passed == total:
        print("🎉 ALL TESTS PASSED! System is fully operational.")
    elif passed >= total * 0.7:
        print("⚠️  MOSTLY WORKING. Some issues need attention.")
    else:
        print("❌ CRITICAL ISSUES. Please check configuration.")
    print("=" * 60 + "\n")
    
    return passed, failed

if __name__ == "__main__":
    try:
        passed, failed = run_all_tests()
        sys.exit(0 if failed == 0 else 1)
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user.")
        sys.exit(1)
