import httpx

client = httpx.Client(timeout=10)

# 1. Admin login with 123
r1 = client.post('http://45.130.148.47/api/admin/login', json={"username": "admin", "password": "123"})
print("Admin with 123:", r1.status_code, r1.json())
assert r1.status_code == 200

# 2. Admin login with root / @WSX1qaz
r2 = client.post('http://45.130.148.47/api/admin/login', json={"username": "root", "password": "@WSX1qaz"})
print("Root with @WSX1qaz:", r2.status_code, r2.json())
assert r2.status_code == 200

# 3. Admin login with admin / @WSX1qaz
r3 = client.post('http://45.130.148.47/api/admin/login', json={"username": "admin", "password": "@WSX1qaz"})
print("Admin with @WSX1qaz:", r3.status_code, r3.json())
assert r3.status_code == 200

# 4. Qabul login with qabul / 12345
r4 = client.post('http://45.130.148.47/api/admin/login', json={"username": "qabul", "password": "12345"})
print("Qabul with 12345:", r4.status_code, r4.json())
assert r4.status_code == 200

print("\nALL LOGIN COMBINATIONS VERIFIED SUCCESSFULLY!")

