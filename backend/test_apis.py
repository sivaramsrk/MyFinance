import os
import django
from django.test import Client
import sys

# Load .env file BEFORE Django setup
from dotenv import load_dotenv
load_dotenv()

# Setup Django
# add backend to sys.path to ensure imports work if run from backend dir
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'paper_trade_backend.settings')

from django.conf import settings
django.setup()

# Enable testserver in ALLOWED_HOSTS
if 'testserver' not in settings.ALLOWED_HOSTS:
    settings.ALLOWED_HOSTS = list(settings.ALLOWED_HOSTS) + ['testserver']

from api.models import StockTechnicalData

def test_apis():
    client = Client()
    print("="*50)
    print("Testing Backend APIs")
    print("="*50)

    # 1. Health Check
    print("\n[1] Testing Health Check Endpoint (/api/health/)")
    try:
        response = client.get('/api/health/')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
            print("✅ Health Check Passed")
        else:
            print(f"Response: {response.content.decode()}")
            print("❌ Health Check Failed")
    except Exception as e:
        print(f"❌ Exception: {e}")

    # 2. Upload CSV with record_date
    print("\n[2] Testing CSV Upload Endpoint (/api/upload-csv/) with record_date")
    csv_path = 'api/Nifty50TechnicalSwingTrade_28_01_2026 (2).csv'
    
    if not os.path.exists(csv_path):
        print(f"❌ Error: Sample CSV not found at {csv_path}")
        return

    # Count before
    try:
        using_db = 'aurora' if 'aurora' in settings.DATABASES else 'default'
        print(f"Target Database alias: {using_db}")
        
        initial_count = StockTechnicalData.objects.using(using_db).count()
        print(f"Initial Record Count in '{using_db}': {initial_count}")

        # Test 1: Upload with new date
        print("\n  [2a] Test: Upload with new date (2026-01-28)")
        with open(csv_path, 'rb') as fp:
            response = client.post('/api/upload-csv/', {
                'file': fp,
                'record_date': '2026-01-28'
            })
        
        print(f"  Status Code: {response.status_code}")
        if response.status_code == 201:
            print(f"  Response: {response.json()}")
            print("  ✅ Upload with new date passed")
        else:
            print(f"  Response: {response.json()}")
            print("  ❌ Upload failed")
        
        # Test 2: Upload same date without override (should fail)
        print("\n  [2b] Test: Upload same date without override (should fail with 409)")
        with open(csv_path, 'rb') as fp:
            response = client.post('/api/upload-csv/', {
                'file': fp,
                'record_date': '2026-01-28',
                'shouldOverride': '0'
            })
        
        print(f"  Status Code: {response.status_code}")
        print(f"  Response: {response.json()}")
        if response.status_code == 409:
            print("  ✅ Correctly rejected duplicate date")
        else:
            print("  ❌ Should have returned 409 Conflict")
        
        # Test 3: Upload same date with override (should succeed)
        print("\n  [2c] Test: Upload same date with override=1 (should succeed)")
        with open(csv_path, 'rb') as fp:
            response = client.post('/api/upload-csv/', {
                'file': fp,
                'record_date': '2026-01-28',
                'shouldOverride': '1'
            })
        
        print(f"  Status Code: {response.status_code}")
        if response.status_code == 201:
            print(f"  Response: {response.json()}")
            print("  ✅ Override successful")
        else:
            print(f"  Response: {response.json()}")
            print("  ❌ Override failed")
        
        # Test 4: Upload without record_date (should fail)
        print("\n  [2d] Test: Upload without record_date (should fail with 400)")
        with open(csv_path, 'rb') as fp:
            response = client.post('/api/upload-csv/', {'file': fp})
        
        print(f"  Status Code: {response.status_code}")
        print(f"  Response: {response.json()}")
        if response.status_code == 400:
            print("  ✅ Correctly rejected missing record_date")
        else:
            print("  ❌ Should have returned 400 Bad Request")
        
        # Final count
        final_count = StockTechnicalData.objects.using(using_db).count()
        print(f"\n  Final Record Count in '{using_db}': {final_count}")

    except Exception as e:
        print(f"❌ Exception during upload test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_apis()
