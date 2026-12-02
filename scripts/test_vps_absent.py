import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', port=22, username='root', password='@WSX1qaz', timeout=15)

script = '''
import urllib.request, json

def post(url, payload=None):
    data = json.dumps(payload).encode("utf-8") if payload else None
    headers = {"Content-Type": "application/json"} if payload else {}
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read().decode("utf-8"))

def get(url):
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read().decode("utf-8"))

def delete(url):
    req = urllib.request.Request(url, method="DELETE")
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read().decode("utf-8"))

res1 = post("http://127.0.0.1:8000/api/queue/take", {
    "patient_name": "Test Absent VPS",
    "patient_phone": "+998901234567",
    "doctor_id": 1,
    "source": "web",
    "bypass_time_check": True
})
ticket = res1["ticket"]
t_id = ticket["id"]
print("Take ticket:", ticket["ticket_code"])

# Call patient
res2 = post(f"http://127.0.0.1:8000/api/queue/call/{t_id}")
print("Call patient:", res2["success"])

# Skip absent
res3 = post(f"http://127.0.0.1:8000/api/queue/skip-absent/{t_id}")
print("Skip absent:", res3["success"])

# Check status
state = get("http://127.0.0.1:8000/api/queue/status/1")
t1 = next((u for u in state["upcoming"] if u["id"] == t_id), None)
print("Found in upcoming:", t1 is not None)
if t1:
    print("Call count in upcoming:", t1["call_count"])

# Test 2: Alternating Call Next auto-marks previous as absent
res_a = post("http://127.0.0.1:8000/api/queue/take", {
    "patient_name": "Test A",
    "patient_phone": "+998901111111",
    "doctor_id": 1,
    "source": "web",
    "bypass_time_check": True
})
ta_id = res_a["ticket"]["id"]

res_b = post("http://127.0.0.1:8000/api/queue/take", {
    "patient_name": "Test B",
    "patient_phone": "+998902222222",
    "doctor_id": 1,
    "source": "reception"
})
tb_id = res_b["ticket"]["id"]

# Call patient A
post(f"http://127.0.0.1:8000/api/queue/call/{ta_id}")

# Doctor calls next patient - Patient B is called and Patient A was not present
post("http://127.0.0.1:8000/api/queue/call-next", {"doctor_id": 1})

# Check state - Patient A must NOT disappear and must be in upcoming with call_count = 1
state = get("http://127.0.0.1:8000/api/queue/status/1")
ta = next((u for u in state["upcoming"] if u["id"] == ta_id), None)
print("Patient A retained in upcoming:", ta is not None)
if ta:
    print("Patient A call_count:", ta["call_count"])

# Clean up
delete(f"http://127.0.0.1:8000/api/queue/{ta_id}")
delete(f"http://127.0.0.1:8000/api/queue/{tb_id}")
print("Test 2 clean up done!")
'''

stdin, stdout, stderr = ssh.exec_command(f'/var/www/cerebro/venv/bin/python -c \'{script}\'')
print("OUTPUT:\n", stdout.read().decode())
err = stderr.read().decode()
if err:
    print("ERROR:\n", err)
ssh.close()