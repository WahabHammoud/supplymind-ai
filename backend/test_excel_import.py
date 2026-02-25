"""
Test script for Excel import functionality
"""
import requests
import json

def test_excel_import():
    """
    Test the Excel import endpoint
    """
    url = "http://127.0.0.1:8000/api/import/excel/"
    
    # Read the Excel file
    with open("sample_supplymind_data.xlsx", "rb") as f:
        files = {"file": f}
        
        try:
            response = requests.post(url, files=files)
            
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            
            if response.status_code == 200:
                result = response.json()
                print("\nImport Results:")
                print(f"Status: {result.get('status')}")
                print(f"Imported: {result.get('imported', {})}")
                print(f"Errors: {result.get('errors', [])}")
                print(f"Processed Sheets: {result.get('processed_sheets', [])}")
            else:
                print(f"Error: {response.text}")
                
        except Exception as e:
            print(f"Request failed: {e}")

def test_import_status():
    """
    Test the import status endpoint
    """
    url = "http://127.0.0.1:8000/api/import/status/"
    
    try:
        response = requests.get(url)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print("\nImport Status:")
            print(f"Status: {result.get('status')}")
            print(f"Total Imports: {result.get('total_imports', 0)}")
            print(f"Last Import: {result.get('last_import')}")
            print(f"Collection Counts: {result.get('collection_counts', {})}")
            
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    print("Testing Excel Import...")
    test_excel_import()
    
    print("\n" + "="*50 + "\n")
    
    print("Testing Import Status...")
    test_import_status()
