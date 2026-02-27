import os
import re

def check_modal_integration():
    print("🔍 Checking Modal Integration...")
    
    # Check if modal component exists
    modal_path = "src/components/AnomalyDetailsModal.tsx"
    if os.path.exists(modal_path):
        print("✅ AnomalyDetailsModal component exists")
    else:
        print("❌ AnomalyDetailsModal component missing")
        return False
    
    # Check if modal is imported in dashboard
    dashboard_path = "src/pages/AnomalyDashboard.tsx"
    if os.path.exists(dashboard_path):
        with open(dashboard_path, 'r') as f:
            content = f.read()
            
        if "import AnomalyDetailsModal" in content:
            print("✅ Modal imported in dashboard")
        else:
            print("❌ Modal not imported in dashboard")
            return False
            
        if "selectedAnomaly" in content:
            print("✅ Modal state variables added")
        else:
            print("❌ Modal state variables missing")
            return False
            
        if "handleViewDetails" in content:
            print("✅ View details handler added")
        else:
            print("❌ View details handler missing")
            return False
            
        if "onViewDetails={handleViewDetails}" in content:
            print("✅ Handler passed to AnomalyCard")
        else:
            print("❌ Handler not passed to AnomalyCard")
            return False
            
        if "<AnomalyDetailsModal" in content:
            print("✅ Modal component rendered")
        else:
            print("❌ Modal component not rendered")
            return False
    else:
        print("❌ Dashboard component missing")
        return False
    
    # Check if AnomalyCard has the Details button
    card_path = "src/components/AnomalyCard.tsx"
    if os.path.exists(card_path):
        with open(card_path, 'r') as f:
            content = f.read()
            
        if "Details" in content and "onClick={() => onViewDetails?.(anomaly)}" in content:
            print("✅ Details button exists in AnomalyCard")
        else:
            print("❌ Details button missing or broken in AnomalyCard")
            return False
    else:
        print("❌ AnomalyCard component missing")
        return False
    
    print("\n🎉 Modal integration complete!")
    print("📱 The Details button should now show a detailed modal when clicked.")
    return True

if __name__ == "__main__":
    check_modal_integration()
