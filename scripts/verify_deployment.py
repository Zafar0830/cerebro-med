import httpx

def test_endpoints():
    client = httpx.Client(timeout=10)
    
    # 1. Doctor page
    r = client.get('http://45.130.148.47/doctor')
    print("Doctor Status:", r.status_code)
    assert r.status_code == 200
    assert "min-w-[650px]" in r.text
    assert "To'lov / Holati" in r.text
    assert "min-w-[180px]" in r.text
    print(" [PASS] Doctor page layout and width checks passed!")

    # 2. Admin page
    r2 = client.get('http://45.130.148.47/admin')
    print("Admin Status:", r2.status_code)
    assert r2.status_code == 200
    assert "onsubmit=\"handleLogin(event); return false;\"" in r2.text
    assert "selectQuickAccount" in r2.text
    assert "handleLogin(null)" in r2.text
    print(" [PASS] Admin login form and quick accounts script passed!")

    # 3. Test API Admin Login
    login_res = client.post('http://45.130.148.47/api/admin/login', json={"username": "admin", "password": "123"})
    print("Login API Status:", login_res.status_code, login_res.json())
    assert login_res.status_code == 200
    assert login_res.json().get("success") is True
    print(" [PASS] Admin API authentication passed!")

    # 4. Test Reception Login
    qabul_res = client.post('http://45.130.148.47/api/admin/login', json={"username": "qabul", "password": "12345"})
    print("Qabul Login API Status:", qabul_res.status_code, qabul_res.json())
    assert qabul_res.status_code == 200
    assert qabul_res.json().get("success") is True
    print(" [PASS] Qabul API authentication passed!")

    print("\n ALL VERIFICATIONS SUCCESSFUL ON 45.130.148.47!")

if __name__ == '__main__':
    test_endpoints()

