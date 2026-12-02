import urllib.request
import json

url = "http://45.130.148.47/api/admin/login"
data = json.dumps({"username": "admin", "password": "123"}).encode("utf-8")
headers = {"Content-Type": "application/json"}

print("Testing login from external network to:", url)
req = urllib.request.Request(url, data=data, headers=headers)
try:
    with urllib.request.urlopen(req) as resp:
        print("Status:", resp.status)
        print("Response:", resp.read().decode())
except urllib.error.HTTPError as e:
    print("HTTPError:", e.code, e.read().decode())
except Exception as e:
    print("Error:", e)

url_8000 = "http://45.130.148.47:8000/api/admin/login"
print("\nTesting login from external network to:", url_8000)
req_8000 = urllib.request.Request(url_8000, data=data, headers=headers)
try:
    with urllib.request.urlopen(req_8000) as resp:
        print("Status (8000):", resp.status)
        print("Response (8000):", resp.read().decode())
except urllib.error.HTTPError as e:
    print("HTTPError (8000):", e.code, e.read().decode())
except Exception as e:
    print("Error (8000):", e)

