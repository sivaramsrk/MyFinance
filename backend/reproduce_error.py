import requests
import io

url = 'http://localhost:8000/api/upload-csv/'
data = {
    'record_date': '2026-02-06',
    'shouldOverride': '1'
}
files = {
    'file': ('test.csv', 'Ticker,Name,Close Price\nAAPL,Apple,150.0')
}

try:
    response = requests.post(url, data=data, files=files)
    print(f"Status Code: {response.status_code}")
    print("Response Body:")
    print(response.text)
except Exception as e:
    print(f"Request failed: {e}")
