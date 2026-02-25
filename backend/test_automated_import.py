"""
Test script for automated Excel import functionality
"""
import requests
import json
import time

def test_automated_import():
    """
    Test the automated Excel import with AI processing
    """
    base_url = "http://127.0.0.1:8000"
    
    print("🤖 SupplyMind AI Automated Import Test")
    print("=" * 50)
    
    # Test 1: Automated Import Upload
    print("\n1. Testing Automated Import Upload...")
    try:
        with open("large_sample_supplymind_data.xlsx", "rb") as f:
            files = {"file": f}
            data = {
                "auto_analyze": "true",
                "detect_anomalies": "true", 
                "generate_forecasts": "true"
            }
            
            response = requests.post(f"{base_url}/api/automation/import-excel/", files=files, data=data)
            
            if response.status_code == 200:
                result = response.json()
                task_id = result.get('task_id')
                print(f"   ✅ Task Created: {task_id}")
                print(f"   ✅ Status: {result.get('status')}")
                
                # Test 2: Monitor Task Progress
                print("\n2. Monitoring Task Progress...")
                for i in range(30):  # Monitor for up to 60 seconds
                    time.sleep(2)
                    
                    status_response = requests.get(f"{base_url}/api/automation/status/{task_id}/")
                    if status_response.status_code == 200:
                        status_data = status_response.json()
                        print(f"   📊 Progress: {status_data.get('progress', 0)}% - {status_data.get('message', 'No message')}")
                        
                        if status_data.get('status') in ['completed', 'error']:
                            print(f"\n   🎉 Task {status_data.get('status')}!")
                            
                            if status_data.get('status') == 'completed':
                                results = status_data.get('results', {})
                                imported = results.get('imported', {})
                                ai_results = results.get('ai_results', {})
                                
                                print(f"\n   📈 Import Results:")
                                print(f"      • Inventory: {imported.get('inventory', 0)} items")
                                print(f"      • Orders: {imported.get('orders', 0)} orders")
                                print(f"      • Risk Analytics: {imported.get('risk_analytics', 0)} risks")
                                
                                if ai_results.get('data_analysis'):
                                    print(f"\n   🧠 AI Analysis Results:")
                                    for collection, analysis in ai_results['data_analysis'].items():
                                        if isinstance(analysis, dict) and 'total_records' in analysis:
                                            print(f"      • {collection}: {analysis['total_records']} records analyzed")
                                
                                if ai_results.get('anomaly_detection'):
                                    print(f"\n   🚨 Anomaly Detection Results:")
                                    for collection, anomalies in ai_results['anomaly_detection'].items():
                                        if isinstance(anomalies, dict) and 'anomaly_count' in anomalies:
                                            print(f"      • {collection}: {anomalies['anomaly_count']} anomalies detected")
                                
                                if ai_results.get('forecasts'):
                                    print(f"\n   📊 Forecasting Results:")
                                    for collection, forecast in ai_results['forecasts'].items():
                                        if isinstance(forecast, dict) and 'forecast_period' in forecast:
                                            print(f"      • {collection}: {forecast['forecast_period']} forecast generated")
                                
                                errors = status_data.get('errors', [])
                                if errors:
                                    print(f"\n   ⚠️  Warnings/Errors:")
                                    for error in errors:
                                        print(f"      • {error}")
                            
                            break
                    else:
                        print(f"   ❌ Status check failed: {status_response.status_code}")
                        break
                else:
                    print("   ⏰ Task monitoring timed out")
                    
            else:
                print(f"   ❌ Upload Failed: {response.status_code}")
                print(f"   ❌ Error: {response.text}")
                
    except Exception as e:
        print(f"   ❌ Test Error: {e}")
        return False
    
    # Test 3: List All Tasks
    print("\n3. Testing Task List...")
    try:
        response = requests.get(f"{base_url}/api/automation/tasks/")
        if response.status_code == 200:
            tasks_data = response.json()
            tasks = tasks_data.get('tasks', [])
            print(f"   ✅ Total Tasks: {len(tasks)}")
            
            for task in tasks[:3]:  # Show first 3 tasks
                print(f"      • {task['file_name']} - {task['status']} ({task['progress']}%)")
        else:
            print(f"   ❌ Task List Failed: {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Task List Error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Automated Import Test Completed!")
    
    return True

if __name__ == "__main__":
    test_automated_import()
