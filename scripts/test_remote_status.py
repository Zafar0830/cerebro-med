import urllib.request, json

req = urllib.request.Request('http://45.130.148.47/api/queue/status/0')
with urllib.request.urlopen(req) as response:
    data = json.loads(response.read().decode())
    print('STATUS 0 doctor_id:', data.get('doctor_id'))
    print('STATUS 0 doctor_name:', data.get('doctor_name'))
    print('STATUS 0 total_waiting:', data.get('total_waiting'))
    print('STATUS 0 online_waiting:', data.get('doctor_stats', {}).get('online_waiting'))
    print('STATUS 0 upcoming count:', len(data.get('upcoming', [])))
    for u in data.get('upcoming', []):
        print(f"  -> {u['queue_number']} {u['patient_name']} ({u.get('room_number')} - {u.get('doctor_name')})")

print("\n--- CHECK DOCTOR 2 (Dr. Nilufar Karimova) ---")
req2 = urllib.request.Request('http://45.130.148.47/api/queue/status/2')
with urllib.request.urlopen(req2) as response:
    d2 = json.loads(response.read().decode())
    print('DOC 2 total_waiting:', d2.get('total_waiting'))
    for u in d2.get('upcoming', []):
        print(f"  -> {u['queue_number']} {u['patient_name']}")

